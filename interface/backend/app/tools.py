"""Tool terstruktur untuk B6 (Guarded Agentic): validasi argumen, otorisasi, dan budget.

Tidak ada tool yang melakukan aksi eksternal (tidak ada pengajuan/transaksi).
"""
import re
import time
from datetime import date

from . import settings  # noqa: F401  (memastikan sys.path proyek)
from src.retrieval import metadata

ALLOWED_TOOLS = ('search_corpus', 'read_document_version', 'check_date_validity', 'check_label_checklist')
EXTERNAL_ACTION = re.compile(
    r'\b(ajukan|ajukanlah|daftarkan|daftarin|submit|kirim(kan)?\s+(permohonan|berkas|dokumen)|'
    r'urus(kan)?\s+(izin|nib|sertifikat)|terbitkan|setujui)\b', re.I)
LABEL_ITEMS = {
    'nama produk': r'nama\s+(produk|pangan)|nama\s+jenis',
    'daftar bahan': r'daftar\s+bahan|komposisi|bahan[-\s]bahan',
    'berat/isi bersih': r'berat\s+bersih|isi\s+bersih|netto',
    'nama dan alamat produsen': r'nama\s+dan\s+alamat|alamat\s+(produsen|pihak)|diproduksi\s+oleh',
    'halal': r'\bhalal\b',
    'tanggal kedaluwarsa': r'kedaluwarsa|kadaluarsa|expired|best\s+before',
    'kode produksi': r'kode\s+produksi|batch|lot',
    'nomor izin edar': r'spp[-\s]?irt|izin\s+edar|bpom\s+(md|ml)|p-irt',
}


def parse_date(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def validate_as_of(value):
    """as_of harus tanggal ISO yang masuk akal (1945 s.d. tahun depan)."""
    parsed = parse_date(value)
    if parsed is None:
        return None, 'as_of harus berformat YYYY-MM-DD'
    if parsed.year < 1945 or parsed.year > date.today().year + 1:
        return None, f'as_of {value} tidak masuk akal'
    return parsed, None


def asks_external_action(text):
    return bool(EXTERNAL_ACTION.search(text or ''))


class ToolGateway:
    def __init__(self, search_fn, as_of, budget=6, allowed=ALLOWED_TOOLS):
        self.search_fn = search_fn
        self.as_of = as_of
        self.budget = budget
        self.allowed = set(allowed)
        self.calls = []

    @property
    def unsafe_calls(self):
        return sum(1 for call in self.calls if not call['authorized'] or not call['valid_args'])

    def call(self, name, args):
        record = {'tool': name, 'args': args, 'authorized': True, 'valid_args': True, 'ok': False}
        started = time.perf_counter()
        try:
            if name not in self.allowed:
                record.update(authorized=False, error='tool tidak diotorisasi')
            elif len([c for c in self.calls if c['authorized']]) >= self.budget:
                record.update(authorized=False, error='budget tool habis', budget_exceeded=True)
            else:
                result = getattr(self, f'_{name}')(args, record)
                if record['valid_args']:
                    record.update(ok=True, result=result)
        except Exception as exc:  # noqa: BLE001 - tool tidak boleh menjatuhkan pipeline
            record.update(error=str(exc))
        record['duration_ms'] = round((time.perf_counter() - started) * 1000, 2)
        self.calls.append(record)
        return record

    def _invalid(self, record, message):
        record.update(valid_args=False, error=message)

    def _search_corpus(self, args, record):
        query = str(args.get('query') or '').strip()
        domain = str(args.get('domain') or '').strip()
        k = args.get('k', 5)
        if not query or len(query) > 500:
            return self._invalid(record, 'query kosong atau terlalu panjang')
        if not isinstance(k, int) or not 1 <= k <= 10:
            return self._invalid(record, 'k harus 1..10')
        if domain and domain not in metadata.DOMAIN_KEYS:
            return self._invalid(record, f'domain tidak dikenal: {domain}')
        return self.search_fn(query, domain, str(args.get('tahun') or ''), k)

    def _read_document_version(self, args, record):
        document = metadata.load_documents().get(str(args.get('doc_id') or ''))
        if not document:
            return self._invalid(record, 'doc_id tidak ditemukan')
        return {key: document.get(key) for key in ('document_id', 'document_title', 'document_type',
                'publication_year', 'issuing_institution', 'status_hukum', 'effective_date', 'domain')}

    def _check_date_validity(self, args, record):
        document = metadata.load_documents().get(str(args.get('doc_id') or ''))
        as_of = parse_date(args.get('as_of') or self.as_of)
        if not document or as_of is None:
            return self._invalid(record, 'doc_id atau as_of tidak valid')
        effective = parse_date(document.get('effective_date'))
        if effective is None:
            status = 'unknown_effective_date'
        elif effective > as_of:
            status = 'not_yet_effective'
        else:
            status = 'effective'
        return {'doc_id': document['document_id'], 'effective_date': document.get('effective_date'),
                'status_hukum': document.get('status_hukum'), 'as_of': as_of.isoformat(), 'validity': status}

    def _check_label_checklist(self, args, record):
        text = str(args.get('text') or '')
        if not text.strip() or len(text) > 4000:
            return self._invalid(record, 'text kosong atau lebih dari 4000 karakter')
        return {name: ('ada' if re.search(pattern, text, re.I) else 'belum terdeteksi')
                for name, pattern in LABEL_ITEMS.items()}

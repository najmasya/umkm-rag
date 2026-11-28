"""Metadata dokumen dan pemetaan domain dari struktur folder korpus."""
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCUMENTS = ROOT / 'extracted/jsonl/corpus_documents.jsonl'

DOMAIN_FOLDERS = {
    'pajak': 'pajak',
    'legalitas': 'Dokumen Legalitas',
    'ketenagakerjaan': 'dokumen ketenagakerjaan',
    'pembiayaan': 'dokumen pembiayaan',
    'bpom': 'dokumen bpom',
    'ekspor': 'dokumen ekspor',
    'halal': 'dokumen halal',
    'administrasi': 'Dokumen Administrasi',
    'pangan': 'pangan',
}
DOMAIN_LABELS = {
    'pajak': 'Pajak',
    'legalitas': 'Legalitas Usaha',
    'ketenagakerjaan': 'Ketenagakerjaan',
    'pembiayaan': 'Pembiayaan',
    'bpom': 'BPOM',
    'ekspor': 'Ekspor',
    'halal': 'Halal',
    'administrasi': 'Administrasi',
    'pangan': 'Pangan',
}
DOMAIN_KEYS = tuple(DOMAIN_FOLDERS)
FOLDER_DOMAINS = {folder.casefold(): key for key, folder in DOMAIN_FOLDERS.items()}
DOMAIN_ALIASES = {}
for _key, _folder in DOMAIN_FOLDERS.items():
    for _alias in (_key, _folder, DOMAIN_LABELS[_key]):
        DOMAIN_ALIASES[_alias.casefold()] = _key


def domain_from_path(source_path):
    if not source_path:
        return ''
    parts = Path(str(source_path)).parts
    if len(parts) < 2 or parts[0].casefold() != 'corpus':
        return ''
    return FOLDER_DOMAINS.get(parts[1].casefold(), '')


def resolve_domain(value):
    text = str(value or '').strip()
    if not text:
        return ''
    try:
        return DOMAIN_ALIASES[text.casefold()]
    except KeyError as exc:
        choices = ', '.join(DOMAIN_KEYS)
        raise ValueError(f'Domain tidak dikenal: {text}. Pilihan: {choices}') from exc


def domain_label(value):
    key = resolve_domain(value)
    return DOMAIN_LABELS.get(key, key)


def normalize_year(value, strict=False):
    if value is None:
        return ''
    text = str(value).strip()
    if not text:
        return ''
    if text.endswith('.0') and text[:-2].isdigit():
        text = text[:-2]
    if strict and not (len(text) == 4 and text.isdigit()):
        raise ValueError(f'Tahun tidak valid: {value}. Gunakan format YYYY.')
    return text


@lru_cache(maxsize=1)
def load_documents():
    if not DOCUMENTS.is_file():
        raise ValueError(f'Metadata dokumen tidak ditemukan: {DOCUMENTS.relative_to(ROOT)}')
    documents = {}
    with DOCUMENTS.open(encoding='utf-8-sig') as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f'{DOCUMENTS.name}:{number}: JSON tidak valid') from exc
            doc_id = item.get('document_id')
            if not isinstance(doc_id, str) or not doc_id.strip():
                raise ValueError(f'{DOCUMENTS.name}:{number}: document_id tidak valid')
            item = {**item, 'domain': domain_from_path(item.get('source_path'))}
            documents[doc_id] = item
    return documents


def clear_cache():
    load_documents.cache_clear()


def _documents(documents):
    return load_documents() if documents is None else documents


def doc_ids_for_filters(domain='', instansi='', tahun='', documents=None):
    domain_key = resolve_domain(domain)
    instansi_text = str(instansi or '').strip().casefold()
    year = normalize_year(tahun, strict=True)
    if not domain_key and not instansi_text and not year:
        return None

    allowed = None
    for doc_id, item in _documents(documents).items():
        if domain_key and item.get('domain') != domain_key:
            continue
        if instansi_text and instansi_text not in str(item.get('issuing_institution') or '').casefold():
            continue
        if year and normalize_year(item.get('publication_year')) != year:
            continue
        if allowed is None:
            allowed = set()
        allowed.add(doc_id)
    return allowed or set()


def enrich_payload(payload, documents=None):
    item = _documents(documents).get(payload.get('doc_id'), {})
    domain = payload.get('domain') or item.get('domain') or domain_from_path(payload.get('source_path'))
    enriched = {
        **payload,
        'domain': domain,
        'issuing_institution': payload.get('issuing_institution') or item.get('issuing_institution'),
        'document_type': payload.get('document_type') or item.get('document_type'),
    }
    return enriched

"""Bangun dataset evaluasi retrieval dan qrels dari CSV benchmark beranotasi."""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = ROOT / 'extracted/jsonl/corpus_documents.jsonl'
CHUNKS = ROOT / 'extracted/jsonl/corpus_chunks.jsonl'
DEFAULT_CSV = ROOT / 'tests/BENCHMARK QUERY NLP - fix.csv'
DEFAULT_OUT = ROOT / 'tests/benchmark_v2.jsonl'
DEFAULT_QRELS = ROOT / 'tests/qrels_v2.jsonl'
DEFAULT_REPORT = ROOT / 'outputs/benchmark_v2_mapping_report.json'

MAX_CHUNKS_PER_LOCATOR = 100
TINY_DOC_MAX_CHUNKS = 3

STRICT_PATTERNS = (
    ('PP', r'\b(?:PP|Peraturan\s+Pemerintah(?:\s+Republik\s+Indonesia)?)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('UU', r'\b(?:UU|Undang[- ]Undang(?:\s+Republik\s+Indonesia)?)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('BPOM', r'\b(?:PerBPOM|Peraturan\s+(?:Badan\s+Pengawas\s+Obat\s+dan\s+Makanan|BPOM)(?:\s+Republik\s+Indonesia)?)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('BPJPH', r'\b(?:Kepkaban\s+BPJPH|Keputusan\s+Kepala\s+(?:Badan\s+Penyelenggara\s+Jaminan\s+Produk\s+Halal|BPJPH)(?:\s+Republik\s+Indonesia)?|Peraturan\s+(?:Badan\s+Penyelenggara\s+Jaminan\s+Produk\s+Halal|BPJPH)(?:\s+Republik\s+Indonesia)?|PerBPJPH)\s*(?:Nomor\d*|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('POJK', r'\b(?:POJK|Peraturan\s+Otoritas\s+Jasa\s+Keuangan)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('PERMENKO', r'\b(?:Permenko|Peraturan\s+Menteri\s+Koordinator[^0-9;\n]{0,60}?)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('PMK', r'\b(?:PMK|Peraturan\s+Menteri\s+Keuangan)\s*(?:Nomor|No\.?)?\s*(\d+)(?:\s*[A-Za-z./-]+\s*)?\s*Tahun\s*(\d{4})'),
    ('PERMENDAG', r'\b(?:Permendag|Peraturan\s+Menteri\s+Perdagangan)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('PERMENAKER', r'\b(?:Permenaker|Peraturan\s+Menteri\s+Ketenagakerjaan)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('BKPM', r'\b(?:Peraturan\s+(?:Badan\s+Koordinasi\s+Penanaman\s+Modal|BKPM|Menteri\s+Investasi[^0-9;\n]{0,60}?)|LEG-PERMEN|LEG-BKPM)[-\s]*(?:Nomor|No\.?)?\s*(\d+)[-\s]*(?:Tahun\s*)?(\d{4})'),
    ('PERPRES', r'\b(?:Perpres|Peraturan\s+Presiden)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('KMA', r'\b(?:KMA|Keputusan\s+Menteri\s+Agama)[_\s-]*(?:Nomor|No\.?)?\s*(\d+)[_\s-]*(?:Tahun\s*)?(\d{4})'),
    ('DJP', r'\bPER[-_\s]?(\d+)\s*[/_-]\s*PJ\s*[/_-]\s*(\d{4})'),
    ('BC', r'\bPER[-_\s]?(\d+)\s*[/_-]\s*BC\s*[/_-]\s*(\d{4})'),
    ('KEPGUB', r'\b(?:Kepgub|Keputusan\s+Gubernur)\s+[A-Za-z .]*?(?:Nomor|No\.?)?\s*(\d+)(?:\.\d+)?(?:/[A-Za-z0-9.-]+)?\s*(?:Tahun\s*|/)?(20\d{2})'),
)

FLEX_PATTERNS = (
    ('PP', r'\b(?:PP|Peraturan\s+Pemerintah)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('UU', r'\b(?:UU|Undang[- ]Undang)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('BPOM', r'\b(?:PerBPOM|Peraturan\s+BPOM|perbpom|BPOM)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('BPJPH', r'\b(?:Kepkaban\s+BPJPH|Kepkaban|Keputusan\s+Kepala\s+BPJPH|Peraturan\s+BPJPH|PerBPJPH|BPJPH)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('POJK', r'\bPOJK\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('PERMENKO', r'\b(?:Permenko|Peraturan\s+Menteri\s+Koordinator)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('PMK', r'\b(?:PMK|Peraturan\s+Menteri\s+Keuangan)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('PERMENDAG', r'\b(?:Permendag|Peraturan\s+Menteri\s+Perdagangan)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('PERMENAKER', r'\b(?:Permenaker|Peraturan\s+Menteri\s+Ketenagakerjaan)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('PERPRES', r'\b(?:Perpres|Peraturan\s+Presiden)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('KMA', r'\b(?:KMA|Keputusan\s+Menteri\s+Agama)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('DJP', r'\bPER[-_\s]?(\d+)\s*[/_-]\s*PJ\s*[/_-]\s*(\d{4})'),
    ('BC', r'\bPER[-_\s]?(\d+)\s*[/_-]\s*BC\s*[/_-]\s*(\d{4})'),
    ('KEPGUB', r'\b(?:Kepgub|kepgub|Keputusan\s+Gubernur)\b[^0-9;\n]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
)

PROVINCE_ALIASES = (
    ('jawa barat', ('jawa barat', 'jabar')),
    ('jawa tengah', ('jawa tengah', 'jateng')),
    ('jawa timur', ('jawa timur', 'jatim')),
    ('diy', ('daerah istimewa yogyakarta', 'yogyakarta', 'diy')),
    ('dki jakarta', ('dki jakarta', 'jakarta', 'dki')),
    ('banten', ('banten',)),
    ('sumatera barat', ('sumatera barat', 'sumbar')),
    ('sumatera utara', ('sumatera utara', 'sumut')),
    ('sumatera selatan', ('sumatera selatan', 'sumsel')),
    ('kalimantan selatan', ('kalimantan selatan', 'kalsel')),
    ('kalimantan timur', ('kalimantan timur', 'kaltim')),
    ('sulawesi selatan', ('sulawesi selatan', 'sulsel')),
    ('bali', ('bali',)),
    ('ntb', ('nusa tenggara barat', 'ntb')),
    ('ntt', ('nusa tenggara timur', 'ntt')),
)

TOPIC_KEYWORDS = {
    'ketenagakerjaan': {'pekerja', 'buruh', 'pengusaha', 'upah', 'kerja', 'perjanjian', 'pesangon', 'waktu', 'cuti', 'lembur'},
    'perpajakan umkm': {'pajak', 'wajib', 'peredaran', 'bruto', 'penghasilan', 'tarif', 'npwp', 'spt'},
    'pangan & bpom': {'pangan', 'olahan', 'label', 'izin', 'edar', 'spp', 'irt', 'irtp', 'bpom', 'kemasan'},
    'sertifikasi halal': {'halal', 'produk', 'jaminan', 'bpjph', 'sertifikat', 'penyelia', 'bahan'},
    'legalitas oss': {'perizinan', 'berusaha', 'risiko', 'nib', 'induk', 'oss', 'kbli'},
    'pembiayaan & kur': {'kredit', 'pembiayaan', 'penyalur', 'debitur', 'plafon', 'bunga', 'agunan', 'kur'},
    'ekspor & perdagangan': {'ekspor', 'pabean', 'barang', 'kiriman', 'eksportir', 'asal'},
}

AMENDMENT_SPLIT = re.compile(
    r'\b(?:tentang\s+perubahan(?:\s+\w+)?\s+atas|perubahan(?:\s+\w+)?\s+atas|perubahan[_\s]+(?:pertama|kedua|ketiga|keempat|kelima)?[_\s]*(?:pp|uu|per|pmk|perbpom))\b',
    re.I,
)
PASAL = re.compile(r'\bPasal\s+(\d+[A-Za-z]?)', re.I)
PASAL_LIST = re.compile(r'\bPasal\s+(\d+[A-Za-z]?(?:\s*,\s*(?:Pasal\s*)?\d+[A-Za-z]?)*(?:\s*,?\s*dan\s+(?:Pasal\s*)?\d+[A-Za-z]?)?)', re.I)
BAB = re.compile(r'\bBab\s+([IVXLC]+|\d+(?:\.\d+)?)\b', re.I)
BAB_NAMED = re.compile(r'\bBab\s+([A-Za-z][A-Za-z ]{2,40})', re.I)
HURUF = re.compile(r'\bhuruf\s+([A-Za-z])\b', re.I)
AYAT = re.compile(r'\bayat\b', re.I)
LAMPIRAN = re.compile(r'\bLampiran(?:\s+([IVXLC]+|\d+))?(?:\s+([^;]+))?', re.I)
DIKTUM = re.compile(r'\bDiktum\s+(KESATU|KEDUA|KETIGA|KEEMPAT|KELIMA|KEENAM)\b', re.I)
BAGIAN = re.compile(r'\bBagian\s+([A-Z])\b')
HALAMAN = re.compile(r'\bhalaman\s+(\d+)(?:\s*[-–]\s*(\d+))?\b', re.I)
PAGE_TAG = re.compile(r'<!--\s*Page\s+(\d+)\s*-->', re.I)
STOPWORDS = {
    'yang', 'dan', 'atau', 'untuk', 'dengan', 'dari', 'pada', 'dalam', 'atas', 'tentang',
    'nomor', 'tahun', 'pasal', 'ayat', 'huruf', 'bab', 'bagian', 'poin', 'lampiran',
    'peraturan', 'pemerintah', 'undang', 'menteri', 'keputusan', 'kepala', 'badan',
    'pedoman', 'panduan', 'buku', 'umkm', 'usaha', 'mikro', 'kecil', 'menengah', 'no', 'jo',
}


def _number(value):
    text = str(value)
    return str(int(text)) if text.isdigit() else text


def _unique(values):
    seen = set()
    ordered = []
    for value in values:
        if value not in seen:
            seen.add(value)
            ordered.append(value)
    return ordered


def _normalize(text):
    return re.sub(r'\s+', ' ', str(text or '')).casefold()


def _keywords(text):
    return {w for w in re.findall(r'[a-z0-9]{3,}', _normalize(text)) if w not in STOPWORDS and not w.isdigit()}


def extract_province(text):
    norm = _normalize(text)
    for canon, aliases in PROVINCE_ALIASES:
        for alias in aliases:
            if re.search(r'\b' + re.escape(alias) + r'\b', norm):
                return canon
    return None


def extract_all_regulations(text):
    text = re.sub(r'\s+', ' ', str(text or ''))
    found = []
    for kind, pattern in STRICT_PATTERNS:
        for match in re.finditer(pattern, text, re.I):
            found.append((kind, _number(match.group(1)), match.group(2)))
    for kind, pattern in FLEX_PATTERNS:
        for match in re.finditer(pattern, text, re.I):
            found.append((kind, _number(match.group(1)), match.group(2)))
    for match in re.finditer(r'\b(\d{1,3})[_\s]+(20\d{2})[_\s]+SK[_\s]+Pedoman[_\s]+Sertifikasi[_\s]+Halal', text, re.I):
        found.append(('BPJPH', _number(match.group(1)), match.group(2)))
    for match in re.finditer(r'\b(?:Kepgub|Keputusan\s+Gubernur)[^;\n]{0,60}?/Kep\.(\d+)[A-Za-z0-9.-]*/(20\d{2})', text, re.I):
        found.append(('KEPGUB', _number(match.group(1)), match.group(2)))
    return _unique(found)


def extract_regulation(text):
    found = extract_all_regulations(text)
    return found[0] if found else None


def format_regulation(reg):
    if not reg:
        return ''
    return f'{reg[0]} {reg[1]}/{reg[2]}'


def parse_sources(value):
    return [item.strip() for item in str(value or '').split(',')
            if item.strip() and item.strip() != '-']


def extract_locators(text):
    text = re.sub(r'\s+', ' ', str(text or ''))
    locators = {
        'pasal': [],
        'ayat': [],
        'huruf': [],
        'bab': [],
        'bab_named': [],
        'lampiran': False,
        'lampiran_hint': '',
        'diktum': [],
        'bagian': [],
        'pages': [],
    }
    for list_match in PASAL_LIST.finditer(text):
        for num in re.findall(r'\b(\d+[A-Za-z]?)\b', list_match.group(1)):
            locators['pasal'].append(num.upper())
    for match in PASAL.finditer(text):
        locators['pasal'].append(match.group(1).upper())
    for match in AYAT.finditer(text):
        tail = text[match.end():]
        tail = re.split(r'\b(?:Pasal|Huruf|Bab|Lampiran)\b', tail, maxsplit=1, flags=re.I)[0]
        numbers = re.findall(r'\((\d+)\)', tail) or re.findall(r'\b(\d+)\b', tail)
        locators['ayat'].extend(numbers)
    for match in HURUF.finditer(text):
        locators['huruf'].append(match.group(1).lower())
    for match in BAB.finditer(text):
        locators['bab'].append(match.group(1).upper())
    for match in BAB_NAMED.finditer(text):
        raw_name = match.group(1).strip()
        first_token = raw_name.split()[0]
        if not re.fullmatch(r'[IVXLC]+|\d+', first_token, re.I):
            locators['bab_named'].append(raw_name)
    lamp_match = LAMPIRAN.search(text)
    if lamp_match:
        locators['lampiran'] = True
        locators['lampiran_hint'] = ' '.join(p for p in (lamp_match.group(1), lamp_match.group(2)) if p).strip()
    for match in DIKTUM.finditer(text):
        locators['diktum'].append(match.group(1).upper())
    for match in BAGIAN.finditer(text):
        locators['bagian'].append(match.group(1).upper())
    for match in HALAMAN.finditer(text):
        start = int(match.group(1))
        end = int(match.group(2) or start)
        if start <= end and end - start <= 20:
            locators['pages'].extend(range(start, end + 1))
    for key in ('pasal', 'ayat', 'huruf', 'bab', 'bab_named', 'diktum', 'bagian', 'pages'):
        locators[key] = _unique(locators[key])
    return locators


def has_locator(locators):
    return bool(
        locators['pasal'] or locators['bab'] or locators.get('bab_named')
        or locators['lampiran'] or locators['diktum'] or locators['bagian']
        or locators.get('pages')
    )


def parse_relevant_final(text):
    raw_text = re.sub(r'\s+', ' ', str(text or '')).strip()
    if not raw_text or raw_text == '-':
        return []
    # Normalisasi salah ketik umum seperti "PP No. 28 Tahun 220 Ayat 1" -> "PP No. 28 Tahun 2025 Pasal 220 Ayat 1"
    raw_text = re.sub(r'\b(PP\s*(?:Nomor|No\.?)?\s*28\s*Tahun)\s+220\b', r'\1 2025 Pasal 220', raw_text, flags=re.I)

    segments = []
    current = None
    # Pisahkan antar-klausul/regulasi pada ';', '&', ' / ', atau ' jo '
    parts = re.split(r'\s*(?:;|&|\s/\s|\bjo\.?\s+)\s*', raw_text, flags=re.I)
    for part in parts:
        part = part.strip(' ,.')
        if not part:
            continue
        # Jika satu bagian memuat beberapa regulasi yang dihubungkan dengan 'dan', 'serta', atau ','
        subparts = [part]
        if len(extract_all_regulations(part)) > 1:
            split_subs = re.split(
                r'(?:,\s*(?:serta\s+)?|\s+(?:dan|serta)\s+)(?=(?:penyesuaian\s+dalam\s+)?'
                r'(?:Pasal\s+\d+\s+)?(?:PP|Peraturan|UU|Undang|PerBPOM|Kepkaban|Keputusan|POJK|Permenko|PMK|Permendag|Permenaker|Perpres|KMA|PER-|Kepgub)\b)',
                part,
                flags=re.I,
            )
            if len(split_subs) > 1:
                subparts = [s.strip(' ,.') for s in split_subs if s.strip(' ,.')]

        for chunk in subparts:
            regs = extract_all_regulations(chunk)
            locs = extract_locators(chunk)
            if len(regs) > 1:
                for r in regs:
                    current = r
                    segments.append({
                        'text': chunk,
                        'reg': r,
                        'explicit_reg': True,
                        'province': extract_province(chunk),
                        'locators': locs,
                    })
            else:
                reg = regs[0] if regs else None
                if reg:
                    current = reg
                inherited = reg or (current if has_locator(locs) else None)
                segments.append({
                    'text': chunk,
                    'reg': inherited,
                    'explicit_reg': reg is not None,
                    'province': extract_province(chunk),
                    'locators': locs,
                })
    return segments


def load_documents(path=DOCUMENTS):
    documents = {}
    with Path(path).open(encoding='utf-8-sig') as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f'{Path(path).name}:{number}: JSON tidak valid') from exc
            doc_id = item.get('document_id')
            if not doc_id:
                raise ValueError(f'{Path(path).name}:{number}: document_id tidak valid')
            documents[doc_id] = item
    return documents


def load_chunks(path=CHUNKS):
    chunks = defaultdict(list)
    with Path(path).open(encoding='utf-8-sig') as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                chunk = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f'{Path(path).name}:{number}: JSON tidak valid') from exc
            chunks[chunk['doc_id']].append(chunk)
    return chunks


def is_regulation_document(item, doc_chunks=None):
    filename = str(item.get('original_filename') or '').casefold()
    if filename.endswith('.html') or filename.endswith('.json') or filename.endswith('.md'):
        doc_type = str(item.get('document_type') or '').casefold()
        if 'peraturan' not in doc_type and 'undang-undang' not in doc_type and 'keputusan' not in doc_type:
            return False
    doc_type = str(item.get('document_type') or '').casefold()
    non_regulation = ('siaran pers', 'manual', 'materi', 'formulir', 'leaflet', 'faq', 'publikasi', 'berita')
    if any(keyword in doc_type for keyword in non_regulation):
        return False
    if any(keyword in doc_type for keyword in ('peraturan', 'undang-undang', 'keputusan', 'lampiran peraturan')):
        return True
    title_file = _normalize(f"{item.get('original_filename', '')} {item.get('document_title', '')}")
    if any(k in title_file for k in (
        'peraturan-pemerintah', 'peraturan pemerintah', 'undang-undang', 'kepkaban',
        'keputusan kepala bpjph', 'peraturan badan penyelenggara', 'sk pedoman sertifikasi halal',
        'peraturan-bkpm', 'perbpom', 'permenko', 'permendag', 'permenaker', 'per-30',
    )):
        return True
    if doc_chunks:
        head = _normalize(doc_chunks[0].get('content', '')[:500])
        if any(k in head for k in (
            'peraturan pemerintah republik indonesia',
            'undang-undang republik indonesia',
            'peraturan badan penyelenggara jaminan produk halal',
            'keputusan kepala badan penyelenggara jaminan produk halal',
            'keputusan gubernur',
        )):
            return True
    return False


def document_regulations(item, doc_chunks=None):
    primary_parts = []
    for key in ('original_filename', 'document_title'):
        raw = str(item.get(key) or '')
        head = AMENDMENT_SPLIT.split(raw, maxsplit=1)[0]
        primary_parts.append(head)
    regs = set(extract_all_regulations(' '.join(primary_parts)))
    if not regs and doc_chunks:
        first_text = str(doc_chunks[0].get('content') or '')[:900]
        first_head = re.split(r'\b(?:MENIMBANG|Mengingat)\b', first_text, maxsplit=1)[0]
        first_head = AMENDMENT_SPLIT.split(first_head, maxsplit=1)[0]
        regs.update(extract_all_regulations(first_head))
    elif doc_chunks:
        first_head = re.split(r'\b(?:MENIMBANG|Mengingat)\b', str(doc_chunks[0].get('content') or '')[:600], maxsplit=1)[0]
        for cand in extract_all_regulations(AMENDMENT_SPLIT.split(first_head, maxsplit=1)[0]):
            if cand[0] == 'KEPGUB':
                regs.add(cand)
    return regs


def document_province(item, doc_chunks=None):
    text = f"{item.get('original_filename', '')} {item.get('document_title', '')}"
    prov = extract_province(text)
    if prov or not doc_chunks:
        return prov
    return extract_province(str(doc_chunks[0].get('content') or '')[:400])


def regulation_matches(reg, doc_regs, seg_province=None, doc_province=None):
    if not reg or not doc_regs:
        return False
    if reg[0] == 'KEPGUB' and seg_province and doc_province and seg_province != doc_province:
        return False
    if reg in doc_regs:
        return True
    return any(
        (item[0] == reg[0] or 'UNKNOWN' in (item[0], reg[0]))
        and item[1] == reg[1] and item[2] == reg[2]
        for item in doc_regs
    )


def numbers_similar(left, right):
    left = str(left)
    right = str(right)
    if left == right:
        return True
    if left.isdigit() and right.isdigit():
        if int(left) == int(right):
            return True
        shorter, longer = (left, right) if len(left) <= len(right) else (right, left)
        if longer.startswith(shorter) and len(longer) - len(shorter) <= 1:
            return True
    return False


def regulation_fallback_matches(reg, doc_regs, seg_province=None, doc_province=None):
    if reg[0] == 'KEPGUB' and seg_province and doc_province and seg_province != doc_province:
        return False
    return any(
        item[0] == reg[0] and item[2] == reg[2] and numbers_similar(item[1], reg[1])
        for item in doc_regs
    )


def _is_trivial_penjelasan(chunk):
    content = str(chunk.get('content') or '')
    cleaned = re.sub(r'^#+\s*Pasal\s+\w+\s*', '', content.strip(), flags=re.I)
    cleaned = re.sub(r'\b(?:Ayat|Angka|Huruf)\s*\(?[0-9A-Za-z]+\)?\s*', '', cleaned, flags=re.I)
    cleaned = re.sub(r'TAMBAHAN\s+LEMBARAN\s+NEGARA.*', '', cleaned, flags=re.I | re.S)
    cleaned = re.sub(r'\bSK\s+(?:No|IJo)\s+\w+\s*[A-Z]?\b', '', cleaned, flags=re.I)
    cleaned = re.sub(r'<!--.*?-->', '', cleaned)
    cleaned = re.sub(r'[\s.;:,-]+', ' ', cleaned).strip().casefold()
    return cleaned in ('', 'cukup jelas')


def _filter_penjelasan(candidates):
    return [c for c in candidates if not _is_trivial_penjelasan(c)]


def _ayat_matches(chunk, ayat_numbers):
    content = str(chunk.get('content') or '')
    norm = _normalize(content)
    for ayat in ayat_numbers:
        esc = re.escape(ayat)
        if re.search(rf'(?:^|\n|\s)\(\s*{esc}\s*[\)1lI]', content) or re.search(rf'\bayat\s*\(?\s*{esc}\b', norm):
            return True
    return False


def _disambiguate_omnibus(candidates, context_keywords):
    if len(candidates) <= 1 or not context_keywords:
        return candidates
    babs = {str(c.get('heading_path') or '').rsplit('>', 1)[0] for c in candidates}
    if len(babs) <= 1:
        return candidates
    scored = []
    for chunk in candidates:
        haystack = _keywords(f"{chunk.get('heading_path', '')} {chunk.get('content', '')}")
        scored.append((len(haystack & context_keywords), chunk))
    best = max(score for score, _ in scored)
    if best == 0:
        return candidates
    return [chunk for score, chunk in scored if score > 0 and score >= best - 1]


def _match_pasal(doc_chunks, locators, context_keywords=None):
    matched = set()
    is_omnibus = len(doc_chunks) > 500
    for pasal in locators['pasal']:
        pattern = re.compile(r'\bpasal\s+' + re.escape(pasal.casefold()) + r'\b')
        # Saring 'Cukup jelas.' lebih dulu agar jika heading_path hanya memuat Penjelasan kosong,
        # pencarian jatuh ke batang tubuh di 'content' (mis. Q057 Pasal 47 PP 7/2021).
        candidates = _filter_penjelasan([
            chunk for chunk in doc_chunks
            if pattern.search(_normalize(chunk.get('heading_path')))
        ])
        if not candidates:
            candidates = _filter_penjelasan([
                chunk for chunk in doc_chunks
                if re.search(r'(?:^|\n)\s*#*\s*pasal\s+' + re.escape(pasal.casefold()) + r'\b',
                             str(chunk.get('content') or ''), re.I)
            ])
        if not candidates:
            candidates = _filter_penjelasan([
                chunk for chunk in doc_chunks
                if pattern.search(_normalize(chunk.get('content')))
            ])
        if is_omnibus:
            candidates = _disambiguate_omnibus(candidates, context_keywords)
        if locators['ayat'] and len(candidates) > 1:
            filtered = _filter_penjelasan([chunk for chunk in candidates if _ayat_matches(chunk, locators['ayat'])])
            if filtered:
                candidates = filtered
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def _match_bab(doc_chunks, locators, context_keywords=None):
    matched = set()
    for bab in locators['bab']:
        esc = re.escape(bab.casefold())
        hp_pattern = re.compile(rf'\bbab\s*{esc}\b')
        candidates = [chunk for chunk in doc_chunks
                      if hp_pattern.search(_normalize(chunk.get('heading_path')))]
        if candidates and context_keywords:
            non_penutup = [
                c for c in candidates
                if not re.search(r'^#*\s*bab\s+[ivxlc0-9]+\s+penutup\b', _normalize(c.get('content')))
            ]
            candidates = non_penutup if non_penutup else []
        if not candidates:
            in_section = False
            start_pat = re.compile(rf'(?:^|\n)\s*#*\s*bab\s*{esc}\b', re.I)
            next_bab_pat = re.compile(r'(?:^|\n)\s*#*\s*bab\s*[ivxlc0-9]+\b', re.I)
            for chunk in doc_chunks:
                raw = str(chunk.get('content') or '')
                if not in_section:
                    if start_pat.search(raw) and 'penutup' not in _normalize(raw[:80]):
                        in_section = True
                        candidates.append(chunk)
                else:
                    if next_bab_pat.search(raw) and not start_pat.search(raw):
                        break
                    candidates.append(chunk)
        if not candidates:
            candidates = [chunk for chunk in doc_chunks if hp_pattern.search(_normalize(chunk.get('content')))]
        candidates = _filter_penjelasan(candidates)
        if candidates and context_keywords and len(candidates) > 4:
            narrowed = [c for c in candidates if _keywords(c.get('content')) & context_keywords]
            if narrowed:
                candidates = narrowed
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])

    for bab_title in locators.get('bab_named', []):
        title_kw = _keywords(bab_title)
        if not title_kw:
            continue
        candidates = _filter_penjelasan([
            c for c in doc_chunks
            if title_kw <= _keywords(f"{c.get('heading_path', '')} {c.get('content', '')}")
        ])
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def _match_lampiran(doc_chunks, locators, context_keywords=None):
    if not locators['lampiran']:
        return set()
    hint_kw = _keywords(locators.get('lampiran_hint', ''))
    candidates = [chunk for chunk in doc_chunks
                  if 'lampiran' in _normalize(chunk.get('heading_path'))]
    if not candidates:
        in_lampiran = False
        for chunk in doc_chunks:
            raw = str(chunk.get('content') or '')
            if not in_lampiran:
                if re.search(r'(?:^|\n)\s*(?:#*\s*)?lampiran\b', raw, re.I):
                    in_lampiran = True
                    candidates.append(chunk)
            else:
                candidates.append(chunk)
    # Bila tabel UMK/rincian berada langsung pada Diktum tanpa kata 'Lampiran' (mis. Kepgub Jabar DOC-201), cocokkan hint_kw
    if not candidates and hint_kw:
        candidates = [c for c in doc_chunks if hint_kw <= _keywords(c.get('content'))]
        if not candidates:
            candidates = [c for c in doc_chunks if hint_kw & _keywords(c.get('content'))]
    if not candidates:
        candidates = [chunk for chunk in doc_chunks if 'lampiran' in _normalize(chunk.get('content'))]
    candidates = _filter_penjelasan(candidates)
    if hint_kw and len(candidates) > 2:
        narrowed = [c for c in candidates if hint_kw & _keywords(c.get('content'))]
        if narrowed:
            candidates = narrowed
    elif context_keywords and len(candidates) > 6:
        narrowed = [c for c in candidates if len(context_keywords & _keywords(c.get('content'))) >= 2]
        if narrowed:
            candidates = narrowed
    return {chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR]}


def _match_diktum(doc_chunks, locators):
    matched = set()
    for diktum in locators['diktum']:
        key = diktum.casefold()
        candidates = _filter_penjelasan([
            chunk for chunk in doc_chunks
            if key in _normalize(chunk.get('content'))
            or key in _normalize(chunk.get('heading_path'))
        ])
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def _match_bagian(doc_chunks, locators):
    matched = set()
    for bagian in locators['bagian']:
        pattern = re.compile(r'\bbagian\s+' + re.escape(bagian.casefold()) + r'\b')
        candidates = _filter_penjelasan([
            chunk for chunk in doc_chunks
            if pattern.search(_normalize(chunk.get('heading_path')))
            or pattern.search(_normalize(chunk.get('content'))
            )
        ])
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def _match_pages(doc_chunks, locators):
    pages = set(locators.get('pages') or [])
    if not pages:
        return set()
    matched = set()
    for chunk in _filter_penjelasan(doc_chunks):
        found = {int(m.group(1)) for m in PAGE_TAG.finditer(str(chunk.get('content') or ''))}
        if found & pages:
            matched.add(chunk['chunk_id'])
    return matched


def match_locators(doc_chunks, locators, context_keywords=None):
    matched = set()
    matched.update(_match_pasal(doc_chunks, locators, context_keywords))
    matched.update(_match_bab(doc_chunks, locators, context_keywords))
    matched.update(_match_lampiran(doc_chunks, locators, context_keywords))
    matched.update(_match_diktum(doc_chunks, locators))
    matched.update(_match_bagian(doc_chunks, locators))
    matched.update(_match_pages(doc_chunks, locators))
    return matched


def _find_title_docs(segment_text, documents, question='', expected_answer=''):
    norm = _normalize(segment_text)
    q_norm = _normalize(f'{question} {expected_answer}')
    found = []
    if 'per-30' in norm and 'sikp' in norm:
        found.extend(d for d, item in documents.items() if 'sikp' in _normalize(item.get('original_filename')))
    if 'buku 4' in norm and 'transformasi pembiayaan' in norm:
        found.extend(d for d, item in documents.items() if 'buku 4' in _normalize(item.get('original_filename')))
    if 'buku-003' in norm:
        found.extend(d for d, item in documents.items() if 'buku-003' in _normalize(item.get('original_filename')))
    if 'sihalal' in norm:
        found.extend(d for d, item in documents.items()
                     if d in ('DOC-127', 'DOC-135') or 'sihalal' in _normalize(item.get('original_filename')))
    if 'pedoman kebijakan penyaluran kur' in norm or 'pedoman penyaluran kredit usaha rakyat' in norm:
        found.extend(d for d, item in documents.items() if 'permenko 1 tahun 2026' in _normalize(item.get('original_filename')))
    if 'kbli' in norm or 'klasifikasi baku lapangan usaha' in norm:
        found.extend(d for d in ('DOC-261', 'DOC-224', 'DOC-266') if d in documents)
    if 'ssm ekspor' in norm:
        found.extend(d for d, item in documents.items() if 'ssm ekspor' in _normalize(item.get('original_filename')))
    if 'analisis pasar' in norm and 'lada' in norm:
        found.extend(d for d, item in documents.items() if 'pasar lada' in _normalize(item.get('original_filename')))
    if 'ska' in norm or 'surat keterangan asal' in norm:
        found.extend(
            d for d, item in documents.items()
            if 'surat keterangan asal' in _normalize(item.get('document_title'))
            or 'ssm ekspor' in _normalize(item.get('original_filename'))
        )
    if 'manual coretax' in norm:
        if 'kode otorisasi' in q_norm and 'DOC-052' in documents:
            found.append('DOC-052')
        else:
            found.extend(
                d for d, item in documents.items()
                if 'manual_coretax' in _normalize(item.get('original_filename'))
            )
    if 'uu ppn' in norm or 'uu kup' in norm:
        if 'DOC-019' in documents:
            found.append('DOC-019')
    if 'bpjs ketenagakerjaan' in norm and ('pedoman' in norm or 'iuran' in norm or 'sanksi' in norm):
        found.extend(
            d for d, item in documents.items()
            if 'bpjstk' in _normalize(item.get('original_filename'))
        )
    return _unique(found)


def agreement_label(acid, najma):
    acid = str(acid or '').strip()
    najma = str(najma or '').strip()
    if acid not in ('0', '1') or najma not in ('0', '1'):
        return 'blank'
    if acid == '1' and najma == '1':
        return 'both1'
    if acid == '0' and najma == '0':
        return 'both0'
    return 'disagree'


def map_row(row, documents, chunks, doc_regulations, doc_provinces, reg_primary_docs):
    # Kolom expected_source_ids sengaja diabaikan; pemetaan murni mengikuti is_answerable dan relevant_final.
    is_answerable = str(row.get('is_answerable', 'TRUE')).strip().upper() == 'TRUE'
    relevant_final = re.sub(r'\s+', ' ', str(row.get('relevant_final') or '')).strip()
    if relevant_final == '-':
        relevant_final = ''
    topic_norm = _normalize(row.get('topic', ''))
    context_kw = (
        _keywords(f"{row.get('topic', '')} {relevant_final}")
        | TOPIC_KEYWORDS.get(topic_norm, set())
    )
    notes = []
    gold_docs = []
    gold_chunks = set()
    any_match = False
    used_fallback = False
    any_regulation = False

    if not is_answerable or not relevant_final:
        return {
            'gold_docs': [],
            'gold_chunks': [],
            'gold_level': 'out_of_corpus',
            'gold_quality': 'out_of_corpus',
            'mapping_note': 'unanswerable atau relevant_final kosong; jawaban tidak ada di korpus',
        }

    for segment in parse_relevant_final(relevant_final):
        reg = segment['reg']
        seg_prov = segment.get('province')
        seg_kw = context_kw | _keywords(segment['text'])
        segment_docs = []

        if reg:
            any_regulation = True
            twin_docs = [
                doc for doc in reg_primary_docs.get(reg, ())
                if not seg_prov or doc_provinces.get(doc) in (None, seg_prov)
            ]
            exact_all = [
                doc for doc in documents
                if regulation_matches(reg, doc_regulations.get(doc, set()), seg_prov, doc_provinces.get(doc))
            ]
            primary_all = [doc for doc in exact_all if is_regulation_document(documents.get(doc, {}), chunks.get(doc))]
            resolved = _unique(twin_docs + (primary_all or exact_all))
            if resolved:
                segment_docs = resolved
                any_match = True
            else:
                fallback_all = [
                    doc for doc in documents
                    if regulation_fallback_matches(reg, doc_regulations.get(doc, set()), seg_prov, doc_provinces.get(doc))
                ]
                primary_fb = [doc for doc in fallback_all if is_regulation_document(documents.get(doc, {}), chunks.get(doc))]
                resolved_fb = primary_fb or fallback_all
                if len(resolved_fb) == 1:
                    segment_docs = resolved_fb
                    any_match = True
                    used_fallback = True
                    notes.append(f"regulasi {format_regulation(reg)} tidak persis; fallback ke {resolved_fb[0]}")
                else:
                    notes.append(
                        f"regulasi {format_regulation(reg)} tidak ada di korpus; locator segmen dilewati"
                    )
                    segment_docs = []
        else:
            titled = _find_title_docs(
                segment['text'], documents,
                question=row.get('query', ''),
                expected_answer=row.get('expected_answer', ''),
            )
            if titled:
                segment_docs = titled
                any_match = True

        for doc in segment_docs:
            if doc not in gold_docs:
                gold_docs.append(doc)
            matched = match_locators(chunks.get(doc, []), segment['locators'], seg_kw)
            if matched:
                gold_chunks.update(matched)
            elif has_locator(segment['locators']):
                notes.append(f"locator tidak cocok di {doc}")

    # Pencocokan kode KBLI 5 digit spesifik bila rujukan adalah dokumen KBLI 2020
    if not gold_chunks and gold_docs and 'kbli' in _normalize(relevant_final):
        kbli_codes = set(re.findall(r'\bKBLI\s+(\d{5})\b', str(row.get('expected_answer') or ''), re.I))
        if kbli_codes:
            for doc in gold_docs:
                for ch in _filter_penjelasan(chunks.get(doc, [])):
                    if any(code in str(ch.get('content') or '') for code in kbli_codes):
                        gold_chunks.add(ch['chunk_id'])

    if not gold_chunks and gold_docs:
        tiny_chunks = set()
        for doc in gold_docs:
            doc_chunks = _filter_penjelasan(chunks.get(doc, []))
            if 0 < len(doc_chunks) <= TINY_DOC_MAX_CHUNKS:
                tiny_chunks.update(c['chunk_id'] for c in doc_chunks)
        gold_chunks.update(tiny_chunks)

    if not gold_docs:
        gold_level = 'out_of_corpus'
    elif gold_chunks:
        gold_level = 'chunk'
    else:
        gold_level = 'doc_only'

    if not gold_docs:
        quality = 'out_of_corpus'
    elif any_match:
        quality = 'fallback' if used_fallback else 'ok'
    elif not any_regulation:
        quality = 'unknown'
    else:
        quality = 'secondary'

    return {
        'gold_docs': _unique(gold_docs),
        'gold_chunks': sorted(gold_chunks),
        'gold_level': gold_level,
        'gold_quality': quality,
        'mapping_note': '; '.join(_unique(notes))[:1200],
    }


def build_qrels(records, chunks_by_id):
    qrels = []
    for record in records:
        instance_id = record['id']
        if record['gold_level'] == 'out_of_corpus':
            qrels.append({
                'qrels_id': f'{instance_id}_UNANSWERABLE',
                'instance_id': instance_id,
                'document_id': None,
                'passage_id': None,
                'version': None,
                'relevance_level': 0,
                'stance': 'unanswerable',
                'annotation_rule_version': 'v2.1',
            })
            continue
        if record['gold_chunks']:
            for rank, chunk_id in enumerate(record['gold_chunks'], 1):
                chunk = chunks_by_id.get(chunk_id, {})
                qrels.append({
                    'qrels_id': f'{instance_id}_Q{rank:02d}',
                    'instance_id': instance_id,
                    'document_id': chunk.get('doc_id') or chunk_id.rsplit('_C', 1)[0],
                    'passage_id': chunk_id,
                    'version': str(chunk.get('publication_year') or ''),
                    'relevance_level': 3,
                    'stance': 'supports',
                    'annotation_rule_version': 'v2.1',
                })
        else:
            for rank, doc_id in enumerate(record['gold_docs'], 1):
                qrels.append({
                    'qrels_id': f'{instance_id}_D{rank:02d}',
                    'instance_id': instance_id,
                    'document_id': doc_id,
                    'passage_id': None,
                    'version': None,
                    'relevance_level': 2,
                    'stance': 'supports',
                    'annotation_rule_version': 'v2.1',
                })
    return qrels


def build_dataset(csv_path=DEFAULT_CSV):
    csv_path = Path(csv_path)
    with csv_path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    documents = load_documents()
    chunks = load_chunks()
    doc_regs = {doc_id: document_regulations(item, chunks.get(doc_id)) for doc_id, item in documents.items()}
    doc_provs = {doc_id: document_province(item, chunks.get(doc_id)) for doc_id, item in documents.items()}
    reg_primary_docs = defaultdict(list)
    for doc_id, regs in doc_regs.items():
        if is_regulation_document(documents[doc_id], chunks.get(doc_id)):
            for reg in regs:
                reg_primary_docs[reg].append(doc_id)

    records = []
    for row in rows:
        raw_rf = re.sub(r'\s+', ' ', str(row.get('relevant_final') or '')).strip()
        clean_rf = '' if raw_rf == '-' else raw_rf
        mapped = map_row(row, documents, chunks, doc_regs, doc_provs, reg_primary_docs)
        record = {
            'id': row.get('id', '').strip(),
            'question': row.get('query', '').strip(),
            'query': row.get('query', '').strip(),
            'topic': row.get('topic', '').strip(),
            'difficulty': row.get('difficulty', '').strip(),
            'query_type': row.get('query_type', '').strip(),
            'is_answerable': str(row.get('is_answerable', '')).strip().upper() == 'TRUE',
            'expected_answer': row.get('expected_answer', ''),
            'relevant_final': clean_rf,
            **mapped,
        }
        records.append(record)

    levels = Counter(record['gold_level'] for record in records)
    qualities = Counter(record['gold_quality'] for record in records)
    report = {
        'csv': str(csv_path),
        'total': len(records),
        'gold_level': dict(levels),
        'gold_quality': dict(qualities),
        'is_answerable': dict(Counter('TRUE' if record['is_answerable'] else 'FALSE'
                                      for record in records)),
        'out_of_corpus_ids': [record['id'] for record in records
                              if record['gold_level'] == 'out_of_corpus'],
        'chunk_rows': [record['id'] for record in records if record['gold_level'] == 'chunk'],
        'doc_only_rows': [record['id'] for record in records if record['gold_level'] == 'doc_only'],
        'suspect_rows': [
            {'id': record['id'], 'gold_docs': record['gold_docs'],
             'relevant_final': record['relevant_final'], 'note': record['mapping_note']}
            for record in records if record['gold_quality'] == 'suspect'
        ],
        'secondary_rows': [
            {'id': record['id'], 'gold_docs': record['gold_docs'],
             'relevant_final': record['relevant_final'], 'note': record['mapping_note']}
            for record in records if record['gold_quality'] == 'secondary'
        ],
        'unmapped_locator_rows': [
            {'id': record['id'], 'gold_docs': record['gold_docs'],
             'relevant_final': record['relevant_final'], 'note': record['mapping_note']}
            for record in records if record['gold_level'] == 'doc_only'
        ],
        'avg_gold_chunks': (
            sum(len(record['gold_chunks']) for record in records) / len(records)
            if records else 0
        ),
    }
    return records, report


def save_jsonl(path, records):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False) + '\n')


def save_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    build = sub.add_parser('build', help='Bangun dataset evaluasi dari CSV benchmark')
    build.add_argument('--csv', type=Path, default=DEFAULT_CSV)
    build.add_argument('--out', type=Path, default=DEFAULT_OUT)
    build.add_argument('--qrels', type=Path, default=DEFAULT_QRELS)
    build.add_argument('--report', type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args(argv)

    try:
        records, report = build_dataset(args.csv)
        chunks_by_id = {
            c['chunk_id']: c
            for group in load_chunks().values()
            for c in group
        }
        qrels = build_qrels(records, chunks_by_id)
        save_jsonl(args.out, records)
        save_jsonl(args.qrels, qrels)
        save_json(args.report, report)
    except (OSError, ValueError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1

    print(json.dumps({
        'total': report['total'],
        'is_answerable': report['is_answerable'],
        'gold_level': report['gold_level'],
        'gold_quality': report['gold_quality'],
        'avg_gold_chunks': round(report['avg_gold_chunks'], 2),
        'qrels_entries': len(qrels),
        'dataset': str(args.out),
        'qrels': str(args.qrels),
        'report': str(args.report),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())

"""Bangun dataset evaluasi retrieval dari CSV benchmark beranotasi."""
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
DEFAULT_CSV = ROOT / 'tests/BENCHMARK QUERY NLP - v2.csv'
DEFAULT_OUT = ROOT / 'tests/benchmark_v2.jsonl'
DEFAULT_REPORT = ROOT / 'outputs/benchmark_v2_mapping_report.json'

MAX_CHUNKS_PER_LOCATOR = 100

STRICT_PATTERNS = (
    ('PP', r'\b(?:PP|Peraturan\s+Pemerintah)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('UU', r'\b(?:UU|Undang[- ]Undang)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('BPOM', r'\b(?:PerBPOM|Peraturan\s+BPOM)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('BPJPH', r'\b(?:Kepkaban\s+BPJPH|Peraturan\s+BPJPH|PerBPJPH)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('POJK', r'\bPOJK\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('PERMENKO', r'\b(?:Permenko|Peraturan\s+Menteri\s+Koordinator)\s*(?:Nomor|No\.?)?\s*(\d+)\s*Tahun\s*(\d{4})'),
    ('DJP', r'\bPER[-\s]?(\d+)\s*[/-]\s*PJ\s*[/-]\s*(\d{4})'),
    ('BC', r'\bPER[-\s]?(\d+)\s*[/-]\s*BC\s*[/-]\s*(\d{4})'),
    ('KEPGUB', r'\bKepgub\s+[A-Za-z .]*?(?:Nomor|No\.?)?\s*(\d+)\s*(?:Tahun\s*)?(\d{4})'),
)

FLEX_PATTERNS = (
    ('PP', r'\b(?:PP|Peraturan\s+Pemerintah)\b[^0-9]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('UU', r'\b(?:UU|Undang[- ]Undang)\b[^0-9]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('BPOM', r'\b(?:PerBPOM|Peraturan\s+BPOM|BPOM)\b[^0-9]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('BPJPH', r'\b(?:Kepkaban\s+BPJPH|Kepkaban|Peraturan\s+BPJPH|PerBPJPH|BPJPH)\b[^0-9]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('POJK', r'\bPOJK\b[^0-9]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('PERMENKO', r'\b(?:Permenko|Peraturan\s+Menteri\s+Koordinator)\b[^0-9]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
    ('DJP', r'\bPER[-\s]?(\d+)\s*[/-]\s*PJ\s*[/-]\s*(\d{4})'),
    ('BC', r'\bPER[-\s]?(\d+)\s*[/-]\s*BC\s*[/-]\s*(\d{4})'),
    ('KEPGUB', r'\bKepgub\b[^0-9]{0,50}(\d{1,4})\D{0,25}(20\d{2})'),
)

GENERIC_NUMBER_YEAR = re.compile(r'\b(\d{1,4})\D{1,20}?(20\d{2})\b')
PASAL = re.compile(r'\bPasal\s+(\d+[A-Za-z]?)', re.I)
BAB = re.compile(r'\bBab\s+([IVXLC]+|\d+)\b', re.I)
HURUF = re.compile(r'\bhuruf\s+([A-Za-z])\b', re.I)
AYAT = re.compile(r'\bayat\b', re.I)
LAMPIRAN = re.compile(r'\bLampiran\b', re.I)
DIKTUM = re.compile(r'\bDiktum\s+(KESATU|KEDUA|KETIGA|KEEMPAT|KELIMA|KEENAM)\b', re.I)
BAGIAN = re.compile(r'\bBagian\s+([A-Z])\b')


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


def extract_all_regulations(text):
    text = re.sub(r'\s+', ' ', str(text or ''))
    found = []
    for kind, pattern in STRICT_PATTERNS:
        for match in re.finditer(pattern, text, re.I):
            found.append((kind, _number(match.group(1)), match.group(2)))
    for kind, pattern in FLEX_PATTERNS:
        for match in re.finditer(pattern, text, re.I):
            found.append((kind, _number(match.group(1)), match.group(2)))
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
        'lampiran': False,
        'diktum': [],
        'bagian': [],
    }
    for match in PASAL.finditer(text):
        locators['pasal'].append(match.group(1).upper())
    for match in AYAT.finditer(text):
        tail = text[match.end():]
        tail = re.split(r'\b(?:Pasal|Huruf|Bab)\b', tail, maxsplit=1, flags=re.I)[0]
        numbers = re.findall(r'\((\d+)\)', tail) or re.findall(r'\b(\d+)\b', tail)
        locators['ayat'].extend(numbers)
    for match in HURUF.finditer(text):
        locators['huruf'].append(match.group(1).lower())
    for match in BAB.finditer(text):
        locators['bab'].append(match.group(1).upper())
    if LAMPIRAN.search(text):
        locators['lampiran'] = True
    for match in DIKTUM.finditer(text):
        locators['diktum'].append(match.group(1).upper())
    for match in BAGIAN.finditer(text):
        locators['bagian'].append(match.group(1).upper())
    for key in ('pasal', 'ayat', 'huruf', 'bab', 'diktum', 'bagian'):
        locators[key] = _unique(locators[key])
    return locators


def has_locator(locators):
    return bool(locators['pasal'] or locators['bab'] or locators['lampiran']
                or locators['diktum'] or locators['bagian'])


def parse_relevant_final(text):
    segments = []
    current = None
    for chunk in re.split(r';', str(text or '')):
        chunk = re.sub(r'\s+', ' ', chunk).strip()
        if not chunk:
            continue
        reg = extract_regulation(chunk)
        if reg:
            current = reg
        segments.append({'text': chunk, 'reg': reg or current, 'locators': extract_locators(chunk)})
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


def document_regulations(item):
    text = ' '.join(str(item.get(key) or '') for key in (
        'document_title', 'original_filename', 'source_path',
    ))
    regs = set(extract_all_regulations(text))
    for match in GENERIC_NUMBER_YEAR.finditer(text):
        regs.add(('UNKNOWN', _number(match.group(1)), match.group(2)))
    return regs


def regulation_matches(reg, doc_regs):
    if reg in doc_regs:
        return True
    return any(item[1] == reg[1] and item[2] == reg[2] for item in doc_regs)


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


def regulation_fallback_matches(reg, doc_regs):
    return any(item[0] == reg[0] and item[2] == reg[2]
               and numbers_similar(item[1], reg[1]) for item in doc_regs)


def is_regulation_document(item):
    doc_type = str(item.get('document_type') or '').casefold()
    if not doc_type:
        return False
    non_regulation = ('panduan', 'informasi', 'siaran pers', 'manual', 'materi',
                      'formulir', 'leaflet', 'faq', 'publikasi', 'berita')
    if any(keyword in doc_type for keyword in non_regulation):
        return False
    return any(keyword in doc_type for keyword in
               ('peraturan', 'undang-undang', 'keputusan', 'lampiran peraturan'))


def _match_pasal(doc_chunks, locators):
    matched = set()
    for pasal in locators['pasal']:
        pattern = re.compile(r'\bpasal\s+' + re.escape(pasal.casefold()) + r'\b')
        candidates = [chunk for chunk in doc_chunks
                      if pattern.search(_normalize(chunk.get('heading_path')))]
        if not candidates:
            candidates = [chunk for chunk in doc_chunks
                          if pattern.search(_normalize(chunk.get('content')))]
        if locators['ayat'] and candidates:
            ayat_patterns = [
                re.compile(r'\bayat\s*\(?\s*' + re.escape(ayat) + r'\b')
                for ayat in locators['ayat']
            ]
            filtered = [chunk for chunk in candidates
                        if any(pattern.search(_normalize(chunk.get('content'))) for pattern in ayat_patterns)]
            if filtered:
                candidates = filtered
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def _match_bab(doc_chunks, locators):
    matched = set()
    for bab in locators['bab']:
        pattern = re.compile(r'\bbab\s+' + re.escape(bab.casefold()) + r'\b')
        candidates = [chunk for chunk in doc_chunks
                      if pattern.search(_normalize(chunk.get('heading_path')))]
        if not candidates:
            candidates = [chunk for chunk in doc_chunks
                          if pattern.search(_normalize(chunk.get('content')))]
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def _match_lampiran(doc_chunks, locators):
    if not locators['lampiran']:
        return set()
    candidates = [chunk for chunk in doc_chunks
                  if 'lampiran' in _normalize(chunk.get('heading_path'))]
    if not candidates:
        candidates = [chunk for chunk in doc_chunks
                      if 'lampiran' in _normalize(chunk.get('content'))]
    return {chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR]}


def _match_diktum(doc_chunks, locators):
    matched = set()
    for diktum in locators['diktum']:
        key = diktum.casefold()
        candidates = [chunk for chunk in doc_chunks
                      if key in _normalize(chunk.get('content'))
                      or key in _normalize(chunk.get('heading_path'))]
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def _match_bagian(doc_chunks, locators):
    matched = set()
    for bagian in locators['bagian']:
        pattern = re.compile(r'\bbagian\s+' + re.escape(bagian.casefold()) + r'\b')
        candidates = [chunk for chunk in doc_chunks
                      if pattern.search(_normalize(chunk.get('heading_path')))
                      or pattern.search(_normalize(chunk.get('content')))]
        matched.update(chunk['chunk_id'] for chunk in candidates[:MAX_CHUNKS_PER_LOCATOR])
    return matched


def match_locators(doc_chunks, locators):
    matched = set()
    matched.update(_match_pasal(doc_chunks, locators))
    matched.update(_match_bab(doc_chunks, locators))
    matched.update(_match_lampiran(doc_chunks, locators))
    matched.update(_match_diktum(doc_chunks, locators))
    matched.update(_match_bagian(doc_chunks, locators))
    return matched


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


def map_row(row, documents, chunks, doc_regulations):
    expected_docs = parse_sources(row.get('expected_source_ids'))
    relevant_final = re.sub(r'\s+', ' ', str(row.get('relevant_final') or '')).strip()
    notes = []
    gold_chunks = set()
    any_match = False
    used_fallback = False
    any_regulation = False

    if not relevant_final:
        return {
            'gold_docs': [],
            'gold_chunks': [],
            'gold_level': 'out_of_corpus',
            'gold_quality': 'out_of_corpus',
            'mapping_note': 'relevant_final kosong; jawaban tidak ada di korpus',
        }

    for segment in parse_relevant_final(relevant_final):
        reg = segment['reg']
        candidate_docs = list(expected_docs)
        if reg:
            any_regulation = True
            exact_gold = [doc for doc in expected_docs
                          if regulation_matches(reg, doc_regulations.get(doc, set()))]
            if exact_gold:
                candidate_docs = exact_gold
                any_match = True
            else:
                fallback = [doc for doc in expected_docs
                            if regulation_fallback_matches(reg, doc_regulations.get(doc, set()))]
                if len(fallback) == 1:
                    candidate_docs = fallback
                    any_match = True
                    used_fallback = True
                    notes.append(
                        f"regulasi {format_regulation(reg)} tidak persis; fallback ke {fallback[0]}"
                    )
                else:
                    exact_all = [doc for doc in documents
                                 if regulation_matches(reg, doc_regulations.get(doc, set()))]
                    if exact_all:
                        notes.append(
                            f"regulasi {format_regulation(reg)} ada di doc lain: "
                            f"{', '.join(sorted(exact_all)[:3])}"
                        )
                    else:
                        notes.append(
                            f"regulasi {format_regulation(reg)} tidak ada di korpus; "
                            "pakai expected_source_ids apa adanya"
                        )

        for doc in candidate_docs:
            matched = match_locators(chunks.get(doc, []), segment['locators'])
            if matched:
                gold_chunks.update(matched)
            elif has_locator(segment['locators']):
                notes.append(f"locator tidak cocok di {doc}")

    if not expected_docs:
        gold_level = 'out_of_corpus'
    elif gold_chunks:
        gold_level = 'chunk'
    else:
        gold_level = 'doc_only'

    if any_match:
        quality = 'fallback' if used_fallback else 'ok'
    elif not any_regulation:
        quality = 'unknown'
    elif any(is_regulation_document(documents.get(doc, {})) for doc in expected_docs):
        quality = 'suspect'
    else:
        quality = 'secondary'

    return {
        'gold_docs': expected_docs,
        'gold_chunks': sorted(gold_chunks),
        'gold_level': gold_level,
        'gold_quality': quality,
        'mapping_note': '; '.join(_unique(notes))[:1200],
    }


def build_dataset(csv_path=DEFAULT_CSV):
    csv_path = Path(csv_path)
    with csv_path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    documents = load_documents()
    chunks = load_chunks()
    doc_regs = {doc_id: document_regulations(item) for doc_id, item in documents.items()}

    records = []
    for row in rows:
        mapped = map_row(row, documents, chunks, doc_regs)
        record = {
            'id': row.get('id', '').strip(),
            'question': row.get('query', '').strip(),
            'query': row.get('query', '').strip(),
            'topic': row.get('topic', '').strip(),
            'difficulty': row.get('difficulty', '').strip(),
            'query_type': row.get('query_type', '').strip(),
            'is_answerable': str(row.get('is_answerable', '')).strip().upper() == 'TRUE',
            'expected_answer': row.get('expected_answer', ''),
            'expected_source_ids': parse_sources(row.get('expected_source_ids')),
            'relevant_clause': row.get('relevant_clause', ''),
            'relevant_final': re.sub(r'\s+', ' ', str(row.get('relevant_final') or '')).strip(),
            'acid': str(row.get('Acid', '')).strip(),
            'najma': str(row.get('Najma', '')).strip(),
            'agreement': agreement_label(row.get('Acid'), row.get('Najma')),
            'keputusan': row.get('Keputusan', ''),
            **mapped,
        }
        records.append(record)

    levels = Counter(record['gold_level'] for record in records)
    qualities = Counter(record['gold_quality'] for record in records)
    agreements = Counter(record['agreement'] for record in records)
    report = {
        'csv': str(csv_path),
        'total': len(records),
        'gold_level': dict(levels),
        'gold_quality': dict(qualities),
        'agreement': dict(agreements),
        'is_answerable': dict(Counter('TRUE' if record['is_answerable'] else 'FALSE'
                                      for record in records)),
        'out_of_corpus_ids': [record['id'] for record in records
                              if record['gold_level'] == 'out_of_corpus'],
        'chunk_rows': [record['id'] for record in records if record['gold_level'] == 'chunk'],
        'doc_only_rows': [record['id'] for record in records if record['gold_level'] == 'doc_only'],
        'suspect_rows': [
            {'id': record['id'], 'expected_source_ids': record['expected_source_ids'],
             'relevant_final': record['relevant_final'], 'note': record['mapping_note']}
            for record in records if record['gold_quality'] == 'suspect'
        ],
        'secondary_rows': [
            {'id': record['id'], 'expected_source_ids': record['expected_source_ids'],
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
    build.add_argument('--report', type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args(argv)

    try:
        records, report = build_dataset(args.csv)
        save_jsonl(args.out, records)
        save_json(args.report, report)
    except (OSError, ValueError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1

    print(json.dumps({
        'total': report['total'],
        'gold_level': report['gold_level'],
        'gold_quality': report['gold_quality'],
        'agreement': report['agreement'],
        'avg_gold_chunks': round(report['avg_gold_chunks'], 2),
        'dataset': str(args.out),
        'report': str(args.report),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())

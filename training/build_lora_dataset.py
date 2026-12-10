"""Generator dataset fine-tuning LoRA/QLoRA (B5) selaras stratified split 70:15:15 (test:train:dev).

Menghasilkan pasangan percakapan (system + user KONTEKS/as_of/KLAIM -> assistant kontrak JSON Use Case C)
yang 100% identik dengan format inferensi `B4`/`B5` di `interface/backend/app/pipelines.py`.

Jaminan Etika & Metodologi (ProjectPlan v0.2/v0.3 Bagian 1.3, 6.2, 13):
1. TIDAK membaca `expected_answer` atau membuat contoh dari 70 soal `locked test` (0% kebocoran test).
2. Memanfaatkan 15 soal `train` benchmark pada `lora_train.jsonl` dan 15 soal `dev` benchmark pada `lora_val.jsonl`
   (stratified merata termasuk soal `unanswerable` / `out_of_corpus`), diperkaya klaim sintetis dari korpus regulasi.
3. Seluruh `gold_chunks` milik benchmark dikecualikan dari kandidat klaim sintetis korpus, dan setiap klaim sintetis
   diperiksa kemiripan token Jaccard < 0.40 terhadap seluruh 70 pertanyaan `test` (serta `dev`).
4. Dokumen kandidat klaim sintetis antara `lora_train.jsonl` dan `lora_val.jsonl` dipisah disjoin per `doc_id`.
5. Posisi passage bukti (`[S1]`..`[S5]`) diacak agar model membaca isi konteks, bukan menghafal `[S1]`.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / 'interface' / 'backend') not in sys.path:
    sys.path.insert(0, str(ROOT / 'interface' / 'backend'))

from app import benchmark as ibench, contract as ct
from src import rag
from src.retrieval import metadata

OUT_DIR = ROOT / 'training' / 'data'
STRUCTURED_PROMPT_PATH = ROOT / 'interface' / 'backend' / 'prompts' / 'structured_v1.md'
SEED = 20261205
MAX_BENCHMARK_JACCARD = 0.40

OCR_NOISE = re.compile(r"(?:u,'ajih|climaksud|\(21\s|<!--\s*Page|SK\s+No\s+\d|TAMBAHAN\s+LEMBARAN\s+NEGARA)", re.I)
CROSS_REF = re.compile(
    r'\s*sebagaimana\s+dimaksud\s+(?:dalam|pada)\s+(?:Pasal\s+\d+[A-Za-z]?|ayat\s*\(\d+\)|huruf\s+[a-z])'
    r'(?:\s*(?:ayat\s*\(\d+\)|huruf\s+[a-z]|dan\s+ayat\s*\(\d+\)))*',
    re.I,
)
PASAL_HEAD = re.compile(r'^#+\s*Pasal\s+(\d+[A-Za-z]?)\b', re.I)

NUMBER_SWAPS = [
    (r'\b5\s*\(\s*lima\s*\)\s*tahun\b', '10 (sepuluh) tahun', '5 (lima) tahun'),
    (r'\b4\s*\(\s*empat\s*\)\s*tahun\b', '8 (delapan) tahun', '4 (empat) tahun'),
    (r'\b3\s*\(\s*tiga\s*\)\s*tahun\b', '7 (tujuh) tahun', '3 (tiga) tahun'),
    (r'\b7\s*\(\s*tujuh\s*\)\s*tahun\b', '2 (dua) tahun', '7 (tujuh) tahun'),
    (r'\b2\s*\(\s*dua\s*\)\s*tahun\b', '6 (enam) tahun', '2 (dua) tahun'),
    (r'\b1\s*\(\s*satu\s*\)\s*tahun\b', '5 (lima) tahun', '1 (satu) tahun'),
    (r'\b30\s*\(\s*tiga\s+puluh\s*\)\s*hari\b', '90 (sembilan puluh) hari', '30 (tiga puluh) hari'),
    (r'\b14\s*\(\s*empat\s+belas\s*\)\s*hari\b', '60 (enam puluh) hari', '14 (empat belas) hari'),
    (r'\b7\s*\(\s*tujuh\s*\)\s*hari\b', '45 (empat puluh lima) hari', '7 (tujuh) hari'),
    (r'\b6\s*\(\s*enam\s*\)\s*bulan\b', '24 (dua puluh empat) bulan', '6 (enam) bulan'),
    (r'\b3\s*\(\s*tiga\s*\)\s*bulan\b', '18 (delapan belas) bulan', '3 (tiga) bulan'),
    (r'\b12\s*\(\s*dua\s+belas\s*\)\s*bulan\b', '36 (tiga puluh enam) bulan', '12 (dua belas) bulan'),
]

OUT_OF_SCOPE_CLAIMS = [
    'Perusahaan pelayaran kapal pesiar asing wajib membayar retribusi sandar khusus sebesar 12% di pelabuhan internasional.',
    'Maskapai penerbangan komersial berjadwal wajib memiliki minimal 15 pesawat berbadan lebar untuk rute domestik.',
    'Penambang bijih bauksit bawah tanah wajib menyetorkan dana reklamasi ke bank kustodian luar negeri.',
    'Pedagang aset kripto derivatif berjangka wajib menyimpan cadangan emas fisik sebesar 25% di Bank Sentral.',
    'Rumah sakit pendidikan wajib melakukan uji klinis fase III sebelum meracik obat herbal tradisional untuk pasien rawat jalan.',
    'Pendaftaran hak desain tata letak sirkuit terpadu semikonduktor berlaku selama 50 tahun sejak tanggal penerimaan.',
    'Operator satelit orbit rendah wajib memperbarui izin spektrum frekuensi setiap 6 bulan di Kementerian Komunikasi.',
    'Perusahaan asuransi jiwa syariah wajib menempatkan minimal 40% dana tabarru pada obligasi daerah.',
    'Eksportir kayu bulat hutan tanaman industri dibebaskan dari kewajiban verifikasi legalitas kayu sejak tahun 2025.',
    'Pengelola kawasan ekonomi khusus pariwisata berhak menerbitkan visa kerja permanen tanpa persetujuan imigrasi.',
    'Produsen kendaraan listrik roda empat wajib membangun minimal 500 stasiun penukaran baterai di luar Pulau Jawa.',
    'Notaris pasar modal wajib melaporkan akta akuisisi lintas negara dalam waktu 2 jam melalui bursa efek.',
    'Usaha budidaya mutiara laut dalam wajib membayar pungutan hasil perikanan sebesar 8% dari nilai lelang ekspor.',
    'Lembaga penyiaran televisi berlangganan wajib menyiarkan konten lokal daerah minimal 60% pada jam tayang utama.',
    'Kontraktor hulu minyak dan gas bumi skema gross split berhak mendapatkan pengembalian PPN otomatis dalam 3 hari.',
    'Bank kustodian dana pensiun wajib melaporkan transaksi valuta asing di atas USD 5.000 setiap akhir pekan.',
    'Penyelenggara lelang benda cagar budaya wajib memperoleh izin tertulis dari gubernur dan arkeolog negara.',
    'Perusahaan pembiayaan infrastruktur panas bumi mendapat pembebasan bea masuk alat pengeboran selama 15 tahun.',
]

AMBIGUOUS_CASES = [
    (
        'bpom',
        'Apakah produk makanan kemasan usaha saya wajib daftar BPOM MD atau cukup SPP-IRT?',
        'Untuk menentukan kewajiban SPP-IRT atau izin edar BPOM MD, sebutkan jenis pangan olahan, masa simpan (lebih atau kurang dari 7 hari pada suhu ruang), proses pengolahan (apakah dipasteurisasi/sterilisasi komersial), dan lokasi produksi (rumah tinggal atau fasilitas terpisah).',
    ),
    (
        'pajak',
        'Berapa pajak penghasilan yang harus dibayar usaha kuliner saya tahun ini?',
        'Perlakuan PPh UMKM bergantung pada profil wajib pajak: apakah usaha berbentuk Orang Pribadi atau Badan (PT/CV/Koperasi), berapa total peredaran bruto (omzet) setahun, dan sudah berapa tahun memanfaatkan skema PPh Final?',
    ),
    (
        'halal',
        'Apakah usaha makanan saya bisa langsung ikut sertifikasi halal gratis jalur self-declare?',
        'Kelayakan jalur self-declare bergantung pada jenis bahan baku (apakah seluruh bahan sudah bersertifikat halal/positif list dan tanpa daging sembelihan berisiko), kesederhanaan proses produksi, serta omzet/skala usaha. Mohon jelaskan jenis produk dan bahan utamanya.',
    ),
    (
        'legalitas',
        'Dokumen perizinan apa saja selain NIB yang wajib dimiliki usaha saya di OSS?',
        'Jenis perizinan berusaha di OSS-RBA ditentukan oleh kode KBLI 5 digit dan tingkat risiko kegiatan usaha (rendah, menengah rendah, menengah tinggi, atau tinggi). Sebutkan bidang usaha/KBLI dan skala modal usaha Anda.',
    ),
    (
        'ketenagakerjaan',
        'Berapa gaji minimum yang wajib saya bayarkan kepada karyawan toko saya?',
        'Besaran upah minimum ditentukan oleh lokasi provinsi dan kabupaten/kota tempat bekerja serta apakah usaha memenuhi kriteria usaha mikro dan kecil yang dapat menyepakati upah berdasarkan persentase konsumsi rata-rata masyarakat. Sebutkan lokasi usaha dan skala usaha Anda.',
    ),
    (
        'ekspor',
        'Apakah pengiriman sampel produk UMKM saya ke luar negeri wajib memakai dokumen PEB penuh?',
        'Kewajiban Pemberitahuan Ekspor Barang (PEB) atau Consignment Note (CN) melalui Barang Kiriman bergantung pada berat kotor kiriman, nilai FOB barang, dan apakah penerima fasilitas kepabeanan tertentu. Sebutkan berat kotor dan nilai barang yang dikirim.',
    ),
    (
        'pembiayaan',
        'Berapa plafon maksimal dan syarat agunan jika saya mengajukan KUR untuk modal warung?',
        'Ketentuan plafon dan agunan tambahan KUR berbeda antara KUR Super Mikro, KUR Mikro, dan KUR Kecil, serta bergantung pada riwayat akad sebelumnya. Sebutkan nominal pinjaman yang diajukan dan lama usaha berjalan.',
    ),
]

SYNTHETIC_PROFILES = [
    {'kategori': 'Makanan & Minuman', 'jenis_produk': 'Keripik singkong kemasan', 'skala': 'mikro', 'nib': 'sudah ada'},
    {'kategori': 'Kuliner', 'jenis_produk': 'Sambal bawang botol', 'skala': 'mikro', 'metode_produksi': 'rumah tangga'},
    {'kategori': 'Minuman', 'jenis_produk': 'Kopi bubuk sangrai', 'skala': 'kecil', 'halal': 'proses pengajuan'},
    {'kategori': 'Pangan Olahan', 'jenis_produk': 'Kue kering rumahan', 'skala': 'mikro', 'izin_produk': 'SPP-IRT'},
]


def tokens_for_similarity(text: str) -> set[str]:
    return {w for w in re.findall(r'[a-z0-9]{3,}', text.lower())}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def format_context_block(label: str, chunk: dict) -> str:
    info = rag.source_info(chunk)
    content = chunk['content'][:1800]
    return (
        f"[{label}] doc_id={info['doc_id']} | passage_id={info['chunk_id']} | "
        f"{info.get('document_title') or ''} | {info.get('heading_path') or ''} | "
        f"berlaku_sejak={info.get('effective_date')} | status={info.get('status_hukum')}\n{content}"
    )


def build_user_message(chunks_list: list[dict], claim: str, as_of: str, profile: dict | None = None) -> tuple[str, dict[str, dict]]:
    blocks = []
    sources = {}
    for idx, chunk in enumerate(chunks_list, 1):
        label = f'S{idx}'
        blocks.append(format_context_block(label, chunk))
        sources[label] = {**rag.source_info(chunk), 'label': label, 'content': chunk['content']}
    profile_text = ''
    if profile:
        profile_text = '\nProfil usaha (konteks, bukan bukti regulasi): ' + '; '.join(
            f'{k}={v}' for k, v in profile.items() if v
        )
    user = 'KONTEKS:\n' + '\n\n'.join(blocks) + f'\n\nas_of: {as_of}{profile_text}\nKLAIM: {claim}'
    return user, sources


def extract_clean_statement(chunk: dict, doc: dict) -> dict | None:
    content = chunk.get('content', '').strip()
    if len(content) < 160 or len(content) > 1500 or OCR_NOISE.search(content):
        return None
    m_pasal = PASAL_HEAD.match(content)
    if not m_pasal:
        return None
    pasal_no = m_pasal.group(1)
    body = content[m_pasal.end():].strip()
    body = re.sub(r'\s+', ' ', body)
    # Ambil ayat (1) atau kalimat utuh pertama yang berdiri sendiri
    body = re.sub(r'^\(\s*1\s*\)\s*', '', body)
    sentences = re.split(r'(?<=[.;])\s+', body)
    if not sentences:
        return None
    sent = sentences[0].strip()
    if ':' in sent and len(sentences) > 1 and len(sent) < 110:
        # Kalimat ber-rincian "meliputi: a. ...; b. ..." -> gabungkan poin pertama & kedua
        sent = ' '.join(sentences[:3]).strip()
    sent_clean = CROSS_REF.sub('', sent)
    sent_clean = re.sub(r'\s+,', ',', re.sub(r'\s+', ' ', sent_clean)).strip(' ;')
    if not sent_clean.endswith('.'):
        sent_clean += '.'
    if len(sent_clean) < 65 or len(sent_clean) > 280:
        return None
    if not re.search(
        r'\b(wajib|harus|dapat|dilarang|tidak\s+dikenai|berlaku|paling\s+(?:lama|sedikit|banyak)|sebesar|meliputi|diberikan|dilakukan)\b',
        sent_clean,
        re.I,
    ):
        return None
    # Hindari kalimat yang masih menggantung pada rujukan silang tanpa subjek jelas
    if re.match(r'^(Dalam\s+hal\s+sebagaimana|Ketentuan\s+lebih\s+lanjut\s+mengenai)', sent_clean, re.I):
        return None
    title = (doc.get('document_title') or chunk.get('document_title') or chunk['doc_id']).strip()
    short_title = title if len(title) <= 110 else title[:107].rsplit(' ', 1)[0] + '...'
    return {
        'pasal': pasal_no,
        'sentence': sent_clean,
        'short_title': short_title,
        'domain': doc.get('domain') or 'lainnya',
        'effective_date': chunk.get('effective_date') or doc.get('effective_date'),
        'status_hukum': chunk.get('status_hukum') or doc.get('status_hukum') or 'BERLAKU',
    }


def make_contradiction(sentence: str) -> tuple[str, str] | None:
    """Buat klaim kontrafaktual terkontrol (REFUTED) beserta penjelasan kontradiksinya."""
    for pat, fake_val, true_val in NUMBER_SWAPS:
        if re.search(pat, sentence, re.I):
            mutated = re.sub(pat, fake_val, sentence, count=1, flags=re.I)
            return mutated, f'Klaim menyebut {fake_val}, sedangkan dokumen secara eksplisit menetapkan {true_val}.'
    if re.search(r'\bwajib\b', sentence, re.I) and not re.search(r'\btidak\s+wajib\b', sentence, re.I):
        mutated = re.sub(r'\bwajib\b', 'tidak diwajibkan dan bebas dari kewajiban untuk', sentence, count=1, flags=re.I)
        return mutated, 'Klaim menyatakan tidak wajib, padahal ketentuan pada dokumen mewajibkan hal tersebut.'
    if re.search(r'\bdilarang\b', sentence, re.I):
        mutated = re.sub(r'\bdilarang\b', 'diperbolehkan secara bebas untuk', sentence, count=1, flags=re.I)
        return mutated, 'Klaim menyatakan diperbolehkan, sedangkan ketentuan pada dokumen secara tegas melarangnya.'
    if re.search(r'\btidak\s+dikenai\b', sentence, re.I):
        mutated = re.sub(r'\btidak\s+dikenai\b', 'tetap wajib dikenai penuh', sentence, count=1, flags=re.I)
        return mutated, 'Klaim menyatakan tetap dikenai, padahal dokumen menetapkan tidak dikenai.'
    if re.search(r'\bdapat\s+dilakukan\s+secara\s+daring\b', sentence, re.I):
        mutated = re.sub(
            r'\bdapat\s+dilakukan\s+secara\s+daring(?:\s+dan/atau\s+luring)?\b',
            'dilarang dilakukan secara daring dan hanya sah secara tatap muka',
            sentence,
            count=1,
            flags=re.I,
        )
        return mutated, 'Klaim melarang pelaksanaan daring, padahal dokumen mengizinkan pelaksanaan secara daring.'
    return None


def pick_distractors(pool: list[dict], exclude_doc_ids: set[str], rng: random.Random, k: int, prefer_domain: str | None = None,
                     max_effective_year: int | None = None) -> list[dict]:
    same = []
    other = []
    for item in pool:
        chunk = item['chunk']
        if chunk['doc_id'] in exclude_doc_ids:
            continue
        if max_effective_year is not None:
            eff = str(item['meta'].get('effective_date') or '')[:4]
            if eff.isdigit() and int(eff) > max_effective_year:
                continue
        if prefer_domain and item['meta']['domain'] == prefer_domain:
            same.append(chunk)
        else:
            other.append(chunk)
    rng.shuffle(same)
    rng.shuffle(other)
    picked = []
    seen_docs = set(exclude_doc_ids)
    for cand in same[:2] + other:
        if cand['doc_id'] in seen_docs:
            continue
        seen_docs.add(cand['doc_id'])
        picked.append(cand)
        if len(picked) >= k:
            break
    return picked


def place_target_among_distractors(targets: list[dict], distractors: list[dict], rng: random.Random) -> tuple[list[dict], list[str]]:
    combined = [('T', idx, t) for idx, t in enumerate(targets)] + [('D', idx, d) for idx, d in enumerate(distractors)]
    rng.shuffle(combined)
    chunks_out = [entry[2] for entry in combined]
    target_labels = [''] * len(targets)
    for pos, (kind, orig_idx, _) in enumerate(combined, 1):
        if kind == 'T':
            target_labels[orig_idx] = f'S{pos}'
    return chunks_out, target_labels


TOPIC_TO_DOMAIN = {
    'Perizinan & Legalitas (NIB/OSS)': 'legalitas',
    'Perpajakan UMKM': 'pajak',
    'Sertifikasi Halal': 'halal',
    'Pangan & BPOM (PIRT/MD)': 'bpom',
    'Pembiayaan & KUR': 'pembiayaan',
    'Ketenagakerjaan UMKM': 'ketenagakerjaan',
    'Ekspor & Kepabeanan UMKM': 'ekspor',
}


def build_benchmark_anchor_examples(
    bench_subset: list[dict],
    raw_chunks: dict[str, dict],
    docs: dict[str, dict],
    distractor_pool: list[dict],
    test_gold_chunks: set[str],
    system_prompt: str,
    rng: random.Random,
    split_name: str,
) -> list[dict]:
    """Konversi split benchmark resmi (`train` -> train, `dev` -> val) menjadi contoh kontrak JSON Use Case C."""
    records: list[dict] = []
    as_of = '2026-12-01'

    for row in bench_subset:
        question = row['question'].strip()
        domain = TOPIC_TO_DOMAIN.get(row.get('topic') or '', 'lainnya')
        is_no_evidence = (not row.get('is_answerable')) or (row.get('gold_level') == 'out_of_corpus')

        if is_no_evidence:
            ctx_chunks = pick_distractors(distractor_pool, set(row.get('gold_docs', [])), rng, k=4, prefer_domain=domain)
            assistant_obj = {
                'atomic_claims': [{
                    'id': 'c1',
                    'text': question,
                    'verdict': 'NOT_ENOUGH_EVIDENCE',
                    'evidence_for': [],
                    'evidence_against': [],
                    'rationale': 'Passage pada konteks tidak memuat ketentuan atau bukti regulasi yang menjawab maupun membantah pertanyaan tersebut.',
                }],
                'final_verdict': 'NOT_ENOUGH_EVIDENCE',
                'abstain_reason': 'Bukti regulasi tidak tersedia di dalam konteks korpus (unanswerable / di luar cakupan korpus).',
                'clarification_needed': None,
                'verification_flags': [],
            }
            category = 'benchmark_unanswerable' if not row.get('is_answerable') else 'benchmark_out_of_corpus'
        else:
            ref_tokens = tokens_for_similarity(
                f"{row.get('expected_answer', '')} {row.get('relevant_final') or row.get('relevant_clause', '')} {question}"
            )
            gold_cids = [cid for cid in row.get('gold_chunks', []) if cid in raw_chunks]
            if gold_cids:
                gold_cids.sort(
                    key=lambda cid: (
                        0 if cid not in test_gold_chunks else 1,
                        -jaccard(ref_tokens, tokens_for_similarity(raw_chunks[cid].get('content', ''))),
                        cid,
                    )
                )
                chosen_raw = [raw_chunks[cid] for cid in gold_cids[:2]]
            else:
                gold_doc_set = set(row.get('gold_docs', []))
                doc_cands = [c for c in raw_chunks.values() if c['doc_id'] in gold_doc_set]
                doc_cands.sort(
                    key=lambda c: (
                        0 if c['chunk_id'] not in test_gold_chunks else 1,
                        -jaccard(ref_tokens, tokens_for_similarity(c.get('content', ''))),
                        c['chunk_id'],
                    )
                )
                chosen_raw = doc_cands[:2]

            targets = [metadata.enrich_payload(c, docs) for c in chosen_raw]
            exclude_docs = set(row.get('gold_docs', [])) | {t['doc_id'] for t in targets}
            distractors = pick_distractors(
                distractor_pool, exclude_docs, rng, k=max(2, 5 - len(targets)), prefer_domain=domain
            )
            ctx_chunks, target_labels = place_target_among_distractors(targets, distractors, rng)
            flags = (
                ['needs_verification_with_authority']
                if any((t.get('status_hukum') or 'BERLAKU') != 'BERLAKU' for t in targets)
                else []
            )
            ans_text = (row.get('expected_answer') or '').strip()
            clause_text = (row.get('relevant_final') or row.get('relevant_clause') or targets[0].get('document_title') or targets[0]['doc_id']).strip()
            cite_str = ', '.join(f'[{lb}]' for lb in target_labels)
            assistant_obj = {
                'atomic_claims': [{
                    'id': 'c1',
                    'text': ans_text,
                    'verdict': 'SUPPORTED',
                    'evidence_for': target_labels,
                    'evidence_against': [],
                    'rationale': f'Didukung oleh {cite_str} ({clause_text}): {ans_text}',
                }],
                'final_verdict': 'SUPPORTED',
                'abstain_reason': None,
                'clarification_needed': None,
                'verification_flags': flags,
            }
            category = f"benchmark_{row.get('slice', 'factoid')}"

        user_msg, sources = build_user_message(ctx_chunks, question, as_of)
        assistant_str = json.dumps(assistant_obj, ensure_ascii=False)
        parsed = ct.build_contract(ct.parse_json(assistant_str), question, as_of, sources, has_context=True)
        assert 'contract_parse_failed' not in parsed['verification_flags'], f"Anchor parse failed ({row['id']})"
        assert 'citation_outside_context' not in parsed['verification_flags'], f"Anchor bad citation ({row['id']})"
        assert parsed['final_verdict'] == assistant_obj['final_verdict'], f"Anchor verdict mismatch ({row['id']})"

        records.append({
            'id': f'{split_name.upper()}-BM-{row["id"]}',
            'benchmark_id': row['id'],
            'split': split_name,
            'category': category,
            'domain': domain,
            'as_of': as_of,
            'verdict': assistant_obj['final_verdict'],
            'source_doc_ids': [c['doc_id'] for c in ctx_chunks],
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_msg},
                {'role': 'assistant', 'content': assistant_str},
            ],
        })
    return records


def build_split_examples(
    candidates: list[dict],
    benchmark_q_tokens: list[tuple[str, set[str]]],
    system_prompt: str,
    rng: random.Random,
    counts: dict[str, int],
    split_name: str,
) -> tuple[list[dict], dict]:
    rng.shuffle(candidates)
    used_chunk_ids: set[str] = set()
    examples: list[dict] = []
    rejected_near_dup = 0
    max_jaccard_seen = 0.0

    def is_safe_claim(claim_text: str) -> bool:
        nonlocal rejected_near_dup, max_jaccard_seen
        toks = tokens_for_similarity(claim_text)
        best = max((jaccard(toks, btoks) for _, btoks in benchmark_q_tokens), default=0.0)
        if best >= MAX_BENCHMARK_JACCARD:
            rejected_near_dup += 1
            return False
        max_jaccard_seen = max(max_jaccard_seen, best)
        return True

    def add_record(category: str, claim: str, as_of: str, ctx_chunks: list[dict], assistant_obj: dict,
                   domain: str, profile: dict | None = None):
        user_msg, sources = build_user_message(ctx_chunks, claim, as_of, profile=profile)
        assistant_str = json.dumps(assistant_obj, ensure_ascii=False)
        # Validasi menggunakan parser kontrak produksi (`contract.py`) agar dijamin 100% selaras
        parsed = ct.build_contract(ct.parse_json(assistant_str), claim, as_of, sources, has_context=True)
        assert 'contract_parse_failed' not in parsed['verification_flags'], f'Parse failed: {assistant_str}'
        assert 'citation_outside_context' not in parsed['verification_flags'], f'Bad citation: {assistant_str}'
        assert parsed['final_verdict'] == assistant_obj['final_verdict'], (
            f"Verdict mismatch: {parsed['final_verdict']} vs {assistant_obj['final_verdict']}"
        )
        examples.append({
            'id': f'{split_name.upper()}-{len(examples) + 1:04d}',
            'split': split_name,
            'category': category,
            'domain': domain,
            'as_of': as_of,
            'verdict': assistant_obj['final_verdict'],
            'source_doc_ids': [c['doc_id'] for c in ctx_chunks],
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_msg},
                {'role': 'assistant', 'content': assistant_str},
            ],
        })

    cursor = 0

    def next_candidate(predicate=None) -> dict | None:
        nonlocal cursor
        for i in range(cursor, len(candidates)):
            item = candidates[i]
            if item['chunk']['chunk_id'] in used_chunk_ids:
                continue
            if predicate and not predicate(item):
                continue
            used_chunk_ids.add(item['chunk']['chunk_id'])
            if i == cursor:
                cursor += 1
            return item
        return None

    # 1. SUPPORTED (single & 2-atomic-claim)
    n_sup_single = int(counts['supported'] * 0.78)
    n_sup_multi = counts['supported'] - n_sup_single
    made = 0
    while made < n_sup_single:
        item = next_candidate()
        if not item:
            break
        meta = item['meta']
        claim = f"Menurut ketentuan yang berlaku, {meta['sentence'][0].lower() + meta['sentence'][1:]}"
        if not is_safe_claim(claim):
            continue
        distractors = pick_distractors(candidates, {item['chunk']['doc_id']}, rng, k=rng.choice([3, 4]), prefer_domain=meta['domain'])
        ctx_chunks, [label] = place_target_among_distractors([item['chunk']], distractors, rng)
        flags = ['needs_verification_with_authority'] if meta['status_hukum'] != 'BERLAKU' else []
        profile = rng.choice(SYNTHETIC_PROFILES) if rng.random() < 0.18 else None
        obj = {
            'atomic_claims': [{
                'id': 'c1',
                'text': meta['sentence'],
                'verdict': 'SUPPORTED',
                'evidence_for': [label],
                'evidence_against': [],
                'rationale': f"Didukung oleh [{label}] ({meta['short_title']}, Pasal {meta['pasal']}) yang menyatakan: {meta['sentence']}",
            }],
            'final_verdict': 'SUPPORTED',
            'abstain_reason': None,
            'clarification_needed': None,
            'verification_flags': flags,
        }
        add_record('supported_single', claim, '2026-12-01', ctx_chunks, obj, meta['domain'], profile=profile)
        made += 1

    made = 0
    while made < n_sup_multi:
        item1 = next_candidate()
        item2 = next_candidate(lambda x: item1 and x['chunk']['doc_id'] != item1['chunk']['doc_id'])
        if not item1 or not item2:
            break
        m1, m2 = item1['meta'], item2['meta']
        claim = f"{m1['sentence']} Selain itu, {m2['sentence'][0].lower() + m2['sentence'][1:]}"
        if not is_safe_claim(claim):
            continue
        distractors = pick_distractors(candidates, {item1['chunk']['doc_id'], item2['chunk']['doc_id']}, rng, k=2, prefer_domain=m1['domain'])
        ctx_chunks, [lab1, lab2] = place_target_among_distractors([item1['chunk'], item2['chunk']], distractors, rng)
        flags = (
            ['needs_verification_with_authority']
            if any(m['status_hukum'] != 'BERLAKU' for m in (m1, m2))
            else []
        )
        obj = {
            'atomic_claims': [
                {
                    'id': 'c1',
                    'text': m1['sentence'],
                    'verdict': 'SUPPORTED',
                    'evidence_for': [lab1],
                    'evidence_against': [],
                    'rationale': f"Didukung oleh [{lab1}] (Pasal {m1['pasal']}): {m1['sentence']}",
                },
                {
                    'id': 'c2',
                    'text': m2['sentence'],
                    'verdict': 'SUPPORTED',
                    'evidence_for': [lab2],
                    'evidence_against': [],
                    'rationale': f"Didukung oleh [{lab2}] (Pasal {m2['pasal']}): {m2['sentence']}",
                },
            ],
            'final_verdict': 'SUPPORTED',
            'abstain_reason': None,
            'clarification_needed': None,
            'verification_flags': flags,
        }
        add_record('supported_multi', claim, '2026-12-01', ctx_chunks, obj, m1['domain'])
        made += 1

    # 2. REFUTED (kontradiksi terkontrol terhadap isi pasal)
    made = 0
    for item in candidates:
        if made >= counts['refuted']:
            break
        if item['chunk']['chunk_id'] in used_chunk_ids:
            continue
        contra = make_contradiction(item['meta']['sentence'])
        if not contra:
            continue
        mutated_claim, reason_diff = contra
        if not is_safe_claim(mutated_claim):
            continue
        used_chunk_ids.add(item['chunk']['chunk_id'])
        meta = item['meta']
        distractors = pick_distractors(candidates, {item['chunk']['doc_id']}, rng, k=rng.choice([3, 4]), prefer_domain=meta['domain'])
        ctx_chunks, [label] = place_target_among_distractors([item['chunk']], distractors, rng)
        flags = ['needs_verification_with_authority'] if meta['status_hukum'] != 'BERLAKU' else []
        obj = {
            'atomic_claims': [{
                'id': 'c1',
                'text': mutated_claim,
                'verdict': 'REFUTED',
                'evidence_for': [],
                'evidence_against': [label],
                'rationale': f"Bertentangan dengan [{label}] ({meta['short_title']}, Pasal {meta['pasal']}). {reason_diff}",
            }],
            'final_verdict': 'REFUTED',
            'abstain_reason': None,
            'clarification_needed': None,
            'verification_flags': flags,
        }
        add_record('refuted', mutated_claim, '2026-12-01', ctx_chunks, obj, meta['domain'])
        made += 1

    # 3. NOT_ENOUGH_EVIDENCE — Out-of-context & Out-of-scope
    n_oos = min(len(OUT_OF_SCOPE_CLAIMS) if split_name == 'train' else 4, counts['no_evidence'] // 2)
    oos_pool = OUT_OF_SCOPE_CLAIMS[:14] if split_name == 'train' else OUT_OF_SCOPE_CLAIMS[14:]
    for claim in oos_pool[:n_oos]:
        if not is_safe_claim(claim):
            continue
        distractors = pick_distractors(candidates, set(), rng, k=4)
        obj = {
            'atomic_claims': [{
                'id': 'c1',
                'text': claim,
                'verdict': 'NOT_ENOUGH_EVIDENCE',
                'evidence_for': [],
                'evidence_against': [],
                'rationale': 'Seluruh passage pada konteks membahas regulasi UMKM lain dan tidak memuat ketentuan mengenai klaim tersebut.',
            }],
            'final_verdict': 'NOT_ENOUGH_EVIDENCE',
            'abstain_reason': 'Konteks tidak memuat bukti regulasi yang relevan dengan klaim (di luar cakupan konteks).',
            'clarification_needed': None,
            'verification_flags': [],
        }
        add_record('no_evidence_out_of_scope', claim, '2026-12-01', distractors, obj, 'out_of_scope')

    n_unmatched_ctx = counts['no_evidence'] - min(n_oos, len(oos_pool))
    made = 0
    while made < n_unmatched_ctx:
        item = next_candidate()
        if not item:
            break
        meta = item['meta']
        claim = meta['sentence']
        if not is_safe_claim(claim):
            continue
        # Ambil konteks HANYA dari domain yang BERBEDA agar klaim benar-benar tidak didukung konteks!
        other_domain_pool = [
            c for c in candidates
            if c['meta']['domain'] != meta['domain'] and c['chunk']['doc_id'] != item['chunk']['doc_id']
        ]
        distractors = pick_distractors(other_domain_pool, {item['chunk']['doc_id']}, rng, k=4)
        # Pastikan tidak ada tumpang tindih kata kunci spesifik secara kebetulan
        claim_kw = tokens_for_similarity(claim)
        ctx_kw = tokens_for_similarity(' '.join(d['content'] for d in distractors))
        if len(claim_kw & ctx_kw) / max(1, len(claim_kw)) > 0.35:
            continue
        obj = {
            'atomic_claims': [{
                'id': 'c1',
                'text': claim,
                'verdict': 'NOT_ENOUGH_EVIDENCE',
                'evidence_for': [],
                'evidence_against': [],
                'rationale': 'Passage yang tersedia pada konteks membahas topik regulasi berbeda dan tidak memuat bukti untuk klaim ini.',
            }],
            'final_verdict': 'NOT_ENOUGH_EVIDENCE',
            'abstain_reason': 'Tidak ditemukan passage yang relevan di dalam konteks untuk memverifikasi klaim.',
            'clarification_needed': None,
            'verification_flags': [],
        }
        add_record('no_evidence_missing_context', claim, '2026-12-01', distractors, obj, meta['domain'])
        made += 1

    # 4. NOT_ENOUGH_EVIDENCE — Temporal mismatch (ketentuan baru berlaku setelah tanggal as_of)
    made = 0
    for item in candidates:
        if made >= counts['temporal_abstain']:
            break
        if item['chunk']['chunk_id'] in used_chunk_ids:
            continue
        eff_str = str(item['meta'].get('effective_date') or '')[:10]
        try:
            eff_date = date.fromisoformat(eff_str)
        except ValueError:
            continue
        if eff_date.year < 2023:
            continue
        as_of_str = f'{eff_date.year - 2}-06-01'
        meta = item['meta']
        claim = f"Per {as_of_str}, {meta['sentence'][0].lower() + meta['sentence'][1:]}"
        if not is_safe_claim(claim):
            continue
        used_chunk_ids.add(item['chunk']['chunk_id'])
        distractors = pick_distractors(
            candidates, {item['chunk']['doc_id']}, rng, k=3, prefer_domain=meta['domain'], max_effective_year=eff_date.year - 2
        )
        ctx_chunks, [label] = place_target_among_distractors([item['chunk']], distractors, rng)
        obj = {
            'atomic_claims': [{
                'id': 'c1',
                'text': claim,
                'verdict': 'NOT_ENOUGH_EVIDENCE',
                'evidence_for': [],
                'evidence_against': [],
                'rationale': (
                    f"Passage [{label}] ({meta['short_title']}, Pasal {meta['pasal']}) baru mulai berlaku pada "
                    f"{eff_str}, sehingga belum berlaku pada tanggal acuan as_of {as_of_str}."
                ),
            }],
            'final_verdict': 'NOT_ENOUGH_EVIDENCE',
            'abstain_reason': f'Ketentuan pada [{label}] belum berlaku pada tanggal as_of ({as_of_str} < {eff_str}).',
            'clarification_needed': None,
            'verification_flags': [],
        }
        add_record('temporal_not_yet_effective', claim, as_of_str, ctx_chunks, obj, meta['domain'])
        made += 1

    # 5. NOT_ENOUGH_EVIDENCE + clarification_needed (pertanyaan UMKM ambigu / profil belum lengkap)
    ambig_templates = AMBIGUOUS_CASES if split_name == 'train' else AMBIGUOUS_CASES[:counts['ambiguous']]
    for idx in range(counts['ambiguous']):
        dom, base_q, clarification = ambig_templates[idx % len(ambig_templates)]
        variant_suffix = [
            '',
            ' Mohon kepastian aturannya untuk usaha baru saya.',
            ' Usaha saya baru berjalan 4 bulan di rumah.',
            ' Saya berencana mulai jualan bulan depan.',
        ][(idx // len(ambig_templates)) % 4]
        question = (base_q + variant_suffix).strip()
        if not is_safe_claim(question):
            continue
        dom_chunks = pick_distractors(candidates, set(), rng, k=4, prefer_domain=dom)
        obj = {
            'atomic_claims': [{
                'id': 'c1',
                'text': base_q,
                'verdict': 'NOT_ENOUGH_EVIDENCE',
                'evidence_for': [],
                'evidence_against': [],
                'rationale': 'Ketentuan regulasi pada konteks memiliki syarat bercabang yang bergantung pada data profil usaha/produk yang belum disampaikan.',
            }],
            'final_verdict': 'NOT_ENOUGH_EVIDENCE',
            'abstain_reason': 'Informasi profil usaha/produk belum cukup untuk menentukan ketentuan yang berlaku secara pasti.',
            'clarification_needed': clarification,
            'verification_flags': [],
        }
        add_record('ambiguous_clarification', question, '2026-12-01', dom_chunks, obj, dom)

    rng.shuffle(examples)
    stats = {
        'n': len(examples),
        'by_verdict': dict(Counter(e['verdict'] for e in examples)),
        'by_category': dict(Counter(e['category'] for e in examples)),
        'by_domain': dict(Counter(e['domain'] for e in examples)),
        'rejected_near_dup_with_benchmark': rejected_near_dup,
        'max_jaccard_with_benchmark': round(max_jaccard_seen, 4),
    }
    return examples, stats


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    system_prompt = STRUCTURED_PROMPT_PATH.read_text(encoding='utf-8').strip()

    bench_rows = ibench.load_rows()
    train_bench_rows = [r for r in bench_rows if r['split'] == 'train']
    dev_bench_rows = [r for r in bench_rows if r['split'] == 'dev']
    test_rows = [r for r in bench_rows if r['split'] == 'test']

    test_gold_chunks = {cid for r in test_rows for cid in r.get('gold_chunks', [])}
    forbidden_chunks = {cid for r in bench_rows for cid in r.get('gold_chunks', [])}
    heldout_q_tokens = [(r['id'], tokens_for_similarity(r['question'])) for r in (dev_bench_rows + test_rows)]

    docs = metadata.load_documents()
    raw_chunks = rag.load_chunks()

    by_doc = defaultdict(list)
    for cid, chunk in raw_chunks.items():
        if cid in forbidden_chunks:
            continue
        doc = docs.get(chunk['doc_id'], {})
        enriched_chunk = metadata.enrich_payload(chunk, docs)
        meta = extract_clean_statement(enriched_chunk, doc)
        if meta:
            by_doc[chunk['doc_id']].append({'chunk': enriched_chunk, 'meta': meta})

    eligible_docs = sorted(by_doc.keys())
    rng.shuffle(eligible_docs)
    val_doc_cutoff = max(12, round(len(eligible_docs) * 0.18))
    val_doc_ids = set(eligible_docs[:val_doc_cutoff])
    train_doc_ids = set(eligible_docs[val_doc_cutoff:])

    train_candidates = [item for did in sorted(train_doc_ids) for item in by_doc[did]]
    val_candidates = [item for did in sorted(val_doc_ids) for item in by_doc[did]]

    train_counts = {'supported': 88, 'refuted': 64, 'no_evidence': 41, 'temporal_abstain': 24, 'ambiguous': 20}
    val_counts = {'supported': 14, 'refuted': 12, 'no_evidence': 7, 'temporal_abstain': 5, 'ambiguous': 5}

    synth_train_examples, synth_train_stats = build_split_examples(
        train_candidates, heldout_q_tokens, system_prompt, rng, train_counts, 'train'
    )
    synth_val_examples, synth_val_stats = build_split_examples(
        val_candidates, heldout_q_tokens, system_prompt, rng, val_counts, 'val'
    )

    bench_train_examples = build_benchmark_anchor_examples(
        train_bench_rows, raw_chunks, docs, train_candidates, test_gold_chunks, system_prompt, rng, 'train'
    )
    bench_val_examples = build_benchmark_anchor_examples(
        dev_bench_rows, raw_chunks, docs, val_candidates, test_gold_chunks, system_prompt, rng, 'val'
    )

    train_examples = synth_train_examples + bench_train_examples
    val_examples = synth_val_examples + bench_val_examples
    rng.shuffle(train_examples)
    rng.shuffle(val_examples)

    def summarize_all(items: list[dict], synth_stats: dict, n_bench: int) -> dict:
        return {
            'n': len(items),
            'n_benchmark_split': n_bench,
            'n_corpus_synthetic': len(items) - n_bench,
            'by_verdict': dict(Counter(e['verdict'] for e in items)),
            'by_category': dict(Counter(e['category'] for e in items)),
            'by_domain': dict(Counter(e['domain'] for e in items)),
            'rejected_near_dup_with_heldout': synth_stats['rejected_near_dup_with_benchmark'],
            'max_synthetic_jaccard_with_heldout': synth_stats['max_jaccard_with_benchmark'],
        }

    train_stats = summarize_all(train_examples, synth_train_stats, len(bench_train_examples))
    val_stats = summarize_all(val_examples, synth_val_stats, len(bench_val_examples))

    train_path = OUT_DIR / 'lora_train.jsonl'
    val_path = OUT_DIR / 'lora_val.jsonl'
    for path, items in ((train_path, train_examples), (val_path, val_examples)):
        with path.open('w', encoding='utf-8') as f:
            for row in items:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')

    # Audit anti-leakage eksplisit terhadap 70 instance locked test
    test_ids = {r['id'] for r in test_rows}
    used_bench_ids = {r['benchmark_id'] for r in (train_examples + val_examples) if 'benchmark_id' in r}
    test_q_tokens = [(r['id'], tokens_for_similarity(r['question'])) for r in test_rows]
    max_synth_test_jacc = 0.0
    for row in synth_train_examples + synth_val_examples:
        claim_line = row['messages'][1]['content'].rsplit('\nKLAIM: ', 1)[-1]
        ctoks = tokens_for_similarity(claim_line)
        for _, ttoks in test_q_tokens:
            max_synth_test_jacc = max(max_synth_test_jacc, jaccard(ctoks, ttoks))

    synth_train_used_docs = {d for r in synth_train_examples for d in r['source_doc_ids']}
    synth_val_used_docs = {d for r in synth_val_examples for d in r['source_doc_ids']}

    manifest = {
        'created_for': 'B5 (B4 + PEFT LoRA/QLoRA) & Ablation A4',
        'base_generator': 'Qwen/Qwen2.5-1.5B-Instruct (identik dengan qwen2.5:1.5b pada B0-B4)',
        'prompt_id': 'structured_v1',
        'prompt_sha256': hashlib.sha256(system_prompt.encode('utf-8')).hexdigest(),
        'seed': SEED,
        'benchmark_split_ratios': {'test': 70, 'train': 15, 'dev': 15},
        'source_provenance': {
            'corpus_file': 'extracted/jsonl/corpus_chunks.jsonl',
            'corpus_sha256': rag.corpus_hash(),
            'benchmark_file': 'tests/benchmark_v2.jsonl',
            'license_note': 'Diturunkan dari split train (15) & dev (15) benchmark_v2 serta dokumen regulasi publik resmi pemerintah Indonesia di korpus berizin proyek.',
            'generation_method': '15 instance benchmark train (ke lora_train) + 15 instance benchmark dev (ke lora_val) dengan stratifikasi unanswerable merata, diperkaya ekstraksi klausa Pasal bersih + kontradiksi terkontrol + konteks distraktor lintas dokumen + kasus temporal & klarifikasi; divalidasi otomatis terhadap parser contract.py.',
        },
        'leakage_audit': {
            'test_instances_count': len(test_rows),
            'train_benchmark_instances_used': len(bench_train_examples),
            'dev_benchmark_instances_used_in_val': len(bench_val_examples),
            'test_benchmark_instances_used_in_train_or_val': len(used_bench_ids & test_ids),
            'benchmark_gold_chunks_excluded_from_synthetic_count': len(forbidden_chunks),
            'synthetic_train_val_doc_overlap_count': len(synth_train_used_docs & synth_val_used_docs),
            'max_synthetic_token_jaccard_against_locked_test': round(max_synth_test_jacc, 4),
            'jaccard_rejection_threshold': MAX_BENCHMARK_JACCARD,
            'passed': (
                len(used_bench_ids & test_ids) == 0
                and max_synth_test_jacc < MAX_BENCHMARK_JACCARD
                and len(synth_train_used_docs & synth_val_used_docs) == 0
            ),
        },
        'files': {
            'train': {'path': 'training/data/lora_train.jsonl', 'sha256': sha256_file(train_path), **train_stats},
            'val': {'path': 'training/data/lora_val.jsonl', 'sha256': sha256_file(val_path), **val_stats},
        },
    }
    manifest_path = OUT_DIR / 'dataset_manifest.json'
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

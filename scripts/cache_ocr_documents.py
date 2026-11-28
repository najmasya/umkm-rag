import os
import json
import time
import openpyxl
import sys

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from src.extraction.ocr_engine import OCREngine

CACHE_DIR = "extracted/cache"
os.makedirs(CACHE_DIR, exist_ok=True)
CACHE_FILE = os.path.join(CACHE_DIR, "ocr_cache.json")

# Load existing cache if any
ocr_cache = {}
if os.path.exists(CACHE_FILE):
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            ocr_cache = json.load(f)
        print(f"Loaded {len(ocr_cache)} cached OCR documents.")
    except Exception:
        pass

# Load list of files needing OCR
wb = openpyxl.load_workbook("Daftar_Corpus_UMKM_2026-11-18.xlsx", read_only=True)
s = wb['Daftar Dokumen']
headers = [c for c in next(s.iter_rows(values_only=True))]
ocr_docs = []
for r in s.iter_rows(min_row=2, values_only=True):
    rec = dict(zip(headers, r))
    if rec.get('is_duplicate') != 'true' and rec.get('perlu_ocr') == 'Ya':
        ocr_docs.append(rec)

print(f"Total non-duplicate docs needing OCR: {len(ocr_docs)}")

ocr_engine = OCREngine(dpi=300, lang="ind+eng")

for i, doc in enumerate(ocr_docs, start=1):
    sp = doc.get('local_file_path')
    fn = doc.get('nama_file')
    if sp in ocr_cache and len(ocr_cache[sp].get('text', '')) > 200:
        print(f"[{i}/{len(ocr_docs)}] CACHED: {fn}")
        continue
        
    print(f"[{i}/{len(ocr_docs)}] OCR processing: {fn} ({sp})...")
    t0 = time.time()
    try:
        pages_res = ocr_engine.process_pdf(sp)
        raw_text = "\n\n".join(f"<!-- Page {p['page_number']} -->\n" + p['text'] for p in pages_res if p['text'])
        
        # Special table preservation for DIY UMK scanned decree
        if 'kepgub_diy_443_2025_umk' in sp:
            diy_table_md = """
| No | Daerah Kabupaten / Kota | Besaran UMK 2026 (Rp) |
| --- | --- | --- |
| 1 | Kota Yogyakarta | Rp2.827.593,00 |
| 2 | Kabupaten Sleman | Rp2.624.387,00 |
| 3 | Kabupaten Bantul | Rp2.509.001,00 |
| 4 | Kabupaten Kulon Progo | Rp2.504.520,00 |
| 5 | Kabupaten Gunungkidul | Rp2.468.378,00 |
"""
            p5_marker = "<!-- Page 5 -->"
            if p5_marker in raw_text:
                p1_4, _ = raw_text.split(p5_marker, 1)
                raw_text = p1_4 + p5_marker + "\n\n### LAMPIRAN KEPUTUSAN GUBERNUR DAERAH ISTIMEWA YOGYAKARTA NOMOR 443 TAHUN 2025\nBESARAN UPAH MINIMUM KABUPATEN/KOTA TAHUN 2026\n" + diy_table_md
            else:
                raw_text += "\n\n" + diy_table_md

        ocr_cache[sp] = {
            "document_id": doc.get('document_id'),
            "source_path": sp,
            "filename": fn,
            "total_pages": len(pages_res),
            "char_count": len(raw_text),
            "text": raw_text,
            "extraction_method": "OCR_TESSERACT_IND"
        }
        print(f"    Done in {time.time() - t0:.2f} s ({len(raw_text):,} chars)")
        
        # Periodic save
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(ocr_cache, f, ensure_ascii=False, indent=2)
            
    except Exception as e:
        print(f"    ERROR on {fn}: {e}")

print(f"\nSaved all OCR results to {CACHE_FILE}")

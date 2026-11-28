import os
import json
import time
import openpyxl
import sys
import io
import pymupdf
import pytesseract
from PIL import Image
from concurrent.futures import ProcessPoolExecutor, as_completed

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

CACHE_DIR = "extracted/cache"
os.makedirs(CACHE_DIR, exist_ok=True)
CACHE_FILE = os.path.join(CACHE_DIR, "ocr_cache.json")

def ocr_single_document(doc_info):
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    doc_id, fn, sp, total_pages = doc_info
    
    t0 = time.time()
    try:
        doc = pymupdf.open(sp)
        pages_text = []
        for idx, page in enumerate(doc, start=1):
            # Check if page has native digital text first
            d_text = page.get_text().strip()
            if len(d_text) > 50:
                pages_text.append(f"<!-- Page {idx} -->\n" + d_text)
                continue
                
            # Otherwise render and OCR
            pix = page.get_pixmap(dpi=150)
            img = Image.open(io.BytesIO(pix.tobytes("png"))).convert('L')
            t_text = pytesseract.image_to_string(img, lang="ind", config="--psm 6").strip()
            pages_text.append(f"<!-- Page {idx} -->\n" + t_text)
        doc.close()
        
        raw_text = "\n\n".join(pages_text)
        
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

        elapsed = time.time() - t0
        return {
            "success": True,
            "document_id": doc_id,
            "source_path": sp,
            "filename": fn,
            "total_pages": len(pages_text),
            "char_count": len(raw_text),
            "text": raw_text,
            "extraction_method": "OCR_TESSERACT_IND",
            "elapsed": elapsed
        }
    except Exception as e:
        return {
            "success": False,
            "source_path": sp,
            "filename": fn,
            "error": str(e)
        }

def main():
    print("=== HIGH-SPEED MULTI-CORE OCR CACHE PIPELINE ===")
    
    # Load list of files needing OCR
    wb = openpyxl.load_workbook("Daftar_Corpus_UMKM_2026-11-18.xlsx", read_only=True)
    s = wb['Daftar Dokumen']
    headers = [c for c in next(s.iter_rows(values_only=True))]
    
    ocr_tasks = []
    for r in s.iter_rows(min_row=2, values_only=True):
        rec = dict(zip(headers, r))
        if rec.get('is_duplicate') != 'true' and rec.get('perlu_ocr') == 'Ya':
            ocr_tasks.append((rec.get('document_id'), rec.get('nama_file'), rec.get('local_file_path'), rec.get('jumlah_halaman')))

    print(f"Total files to process via OCR: {len(ocr_tasks)}")
    
    # Run in parallel with 6 processes
    results_cache = {}
    t_start = time.time()
    
    with ProcessPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(ocr_single_document, t): t for t in ocr_tasks}
        for future in as_completed(futures):
            res = future.result()
            if res.get('success'):
                sp = res['source_path']
                results_cache[sp] = res
                print(f"[DONE] {res['filename']} ({res['total_pages']} pgs, {res['char_count']:,} chars) in {res['elapsed']:.1f}s")
            else:
                print(f"[FAILED] {res['filename']}: {res['error']}")
                
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(results_cache, f, ensure_ascii=False, indent=2)
        
    print(f"\nSuccessfully cached {len(results_cache)} documents in {time.time() - t_start:.1f}s!")
    print(f"Cache file saved at: {CACHE_FILE}")

if __name__ == '__main__':
    main()

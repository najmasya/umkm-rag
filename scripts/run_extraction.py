import sys
import os
import argparse

# Pastikan root workspace masuk ke sys.path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from src.extraction import CorpusExtractor

def main():
    parser = argparse.ArgumentParser(description="Jalankan ekstraksi teks korpus UMKM & regulasi untuk RAG.")
    parser.add_argument("--excel", default="Daftar_Corpus_UMKM_2026-11-18.xlsx", help="Path ke file katalog Excel")
    parser.add_argument("--output", default="extracted", help="Direktori output hasil ekstraksi")
    parser.add_argument("--limit", type=int, default=None, help="Batasi jumlah dokumen yang diekstrak (untuk uji coba)")
    parser.add_argument("--include-duplicates", action="store_true", help="Apakah berkas duplikat juga ikut diekstrak")
    
    args = parser.parse_args()
    
    print(f"=== Menjalankan Pipeline Ekstraksi Korpus RAG ===")
    print(f"Katalog Excel : {args.excel}")
    print(f"Folder Output : {args.output}")
    print(f"Batas Dokumen : {args.limit if args.limit else 'Semua dokumen unik'}")
    print(f"Skip Duplikat : {not args.include_duplicates}")
    print("="*50)
    
    extractor = CorpusExtractor(excel_path=args.excel, output_dir=args.output)
    report = extractor.run(limit=args.limit, skip_duplicates=not args.include_duplicates)

if __name__ == "__main__":
    main()

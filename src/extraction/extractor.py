import os
import json
import time
import re
import datetime
import openpyxl
from typing import Dict, Any, List

from .digital_parser import DigitalParser
from .ocr_engine import OCREngine
from .legal_structure import LegalStructureParser

class CorpusExtractor:
    """
    Orchestrator utama untuk ekstraksi korpus regulasi & panduan UMKM.
    Menghasilkan Markdown auditable, corpus_documents.jsonl, dan corpus_chunks.jsonl.
    """

    def __init__(self, excel_path: str = "Daftar_Corpus_UMKM_2026-11-18.xlsx", output_dir: str = "extracted"):
        self.excel_path = excel_path
        self.output_dir = output_dir
        self.md_dir = os.path.join(output_dir, "markdown")
        self.jsonl_dir = os.path.join(output_dir, "jsonl")
        self.logs_dir = os.path.join(output_dir, "logs")

        os.makedirs(self.md_dir, exist_ok=True)
        os.makedirs(self.jsonl_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)

        self.ocr_engine = OCREngine(dpi=300, lang="ind+eng")
        self.digital_parser = DigitalParser()
        self.legal_parser = LegalStructureParser()

    def sanitize_filename(self, text: str) -> str:
        """Membersihkan nama file agar valid di Windows/Linux."""
        s = re.sub(r'[\\/*?:"<>|]', '_', text)
        s = re.sub(r'\s+', '_', s).strip('_.')
        return s[:100]

    def load_metadata_catalog(self) -> List[Dict[str, Any]]:
        """Membaca daftar dokumen dari Excel."""
        wb = openpyxl.load_workbook(self.excel_path, read_only=True)
        sheet = wb['Daftar Dokumen']
        headers = [c for c in next(sheet.iter_rows(values_only=True))]
        
        records = []
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                records.append(dict(zip(headers, row)))
        wb.close()
        return records

    def process_document(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Memproses satu dokumen secara utuh."""
        file_path = record.get('path_saat_ini')
        if not file_path or not os.path.exists(file_path):
            file_path = record.get('local_file_path')
            
        if not file_path or not os.path.exists(file_path):
            return {"status": "ERROR", "error": f"File not found: {file_path}"}

        ext = os.path.splitext(file_path)[1].lower()
        perlu_ocr = record.get('perlu_ocr', 'Tidak')
        
        pages_data = []
        extraction_method = "UNKNOWN"

        t0 = time.time()
        if ext == '.pdf':
            if perlu_ocr == 'Ya':
                pages_data = self.ocr_engine.process_pdf(file_path, force_ocr_all=True)
                extraction_method = "OCR_TESSERACT_IND"
            elif perlu_ocr == 'Sebagian':
                pages_data = self.ocr_engine.process_pdf(file_path, force_ocr_all=False)
                extraction_method = "HYBRID_DIGITAL_OCR"
            else:
                pages_data = self.digital_parser.parse_pdf_digital(file_path)
                extraction_method = "PDFPLUMBER_FITZ_DIGITAL"
        elif ext in ['.html', '.htm']:
            pages_data = [self.digital_parser.parse_html(file_path)]
            extraction_method = "BEAUTIFULSOUP_HTML"
        elif ext in ['.txt', '.md', '.json']:
            pages_data = [self.digital_parser.parse_plaintext(file_path)]
            extraction_method = f"PLAINTEXT_{ext[1:].upper()}"
        else:
            return {"status": "SKIPPED", "error": f"Unsupported extension: {ext}"}
            
        elapsed = round(time.time() - t0, 2)

        # Gabungkan seluruh halaman
        full_text_blocks = []
        total_chars = 0
        for p in pages_data:
            p_num = p.get('page_number', 1)
            p_txt = p.get('text', '')
            total_chars += len(p_txt)
            if p_txt:
                full_text_blocks.append(f"<!-- Page {p_num} -->\n" + p_txt)

        full_raw_text = "\n\n".join(full_text_blocks)
        
        # Format hierarki legal
        formatted_text = self.legal_parser.format_headings(full_raw_text)
        cleaned_text = self.legal_parser.clean_text(formatted_text)

        # Simpan ke Markdown
        doc_id = record.get('document_id', 'DOC-UNK')
        title = record.get('document_title', 'Dokumen')
        safe_fn = f"{doc_id}_{self.sanitize_filename(title)}.md"
        md_path = os.path.join(self.md_dir, safe_fn)

        yaml_header = f"""---
document_id: "{doc_id}"
title: "{title.replace('"', "'")}"
type: "{record.get('document_type', '')}"
number: "{record.get('document_number') or ''}"
year: {record.get('publication_year') or 'null'}
institution: "{record.get('issuing_institution', '')}"
topic: "{record.get('topic', '')}"
subtopic: "{record.get('subtopic', '')}"
status_hukum: "{record.get('document_status', 'BERLAKU')}"
effective_date: "{record.get('effective_date') or ''}"
source_path: "{record.get('local_file_path', '')}"
extraction_method: "{extraction_method}"
total_pages: {len(pages_data)}
char_count: {total_chars}
extracted_at: "{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
---

# {title}

{cleaned_text}
"""
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(yaml_header)

        # Chunking untuk RAG
        chunks = self.legal_parser.chunk_by_structure(cleaned_text, record, max_chunk_tokens=500)

        # Dokumen tingkat full
        doc_item = {
            "document_id": doc_id,
            "document_title": title,
            "document_type": record.get('document_type'),
            "publication_year": record.get('publication_year'),
            "issuing_institution": record.get('issuing_institution'),
            "topic": record.get('topic'),
            "subtopic": record.get('subtopic'),
            "status_hukum": record.get('document_status', 'BERLAKU'),
            "effective_date": record.get('effective_date'),
            "source_path": record.get('local_file_path'),
            "markdown_file": os.path.relpath(md_path, self.output_dir).replace('\\', '/'),
            "extraction_method": extraction_method,
            "total_pages": len(pages_data),
            "char_count": total_chars,
            "chunk_count": len(chunks),
            "elapsed_seconds": elapsed,
            "text": cleaned_text
        }

        return {
            "status": "SUCCESS",
            "doc_item": doc_item,
            "chunks": chunks,
            "elapsed": elapsed,
            "char_count": total_chars
        }

    def run(self, limit: int = None, skip_duplicates: bool = True) -> Dict[str, Any]:
        """Menjalankan ekstraksi seluruh korpus."""
        records = self.load_metadata_catalog()
        print(f"Loaded {len(records)} records from catalog.")

        if skip_duplicates:
            records = [r for r in records if r.get('is_duplicate') != 'true']
            print(f"Processing {len(records)} unique records (duplicates excluded).")

        if limit:
            records = records[:limit]
            print(f"Limiting to first {limit} records.")

        doc_jsonl_path = os.path.join(self.jsonl_dir, "corpus_documents.jsonl")
        chunk_jsonl_path = os.path.join(self.jsonl_dir, "corpus_chunks.jsonl")
        
        success_count = 0
        error_count = 0
        total_chars_extracted = 0
        total_chunks_extracted = 0
        t_start = time.time()

        with open(doc_jsonl_path, 'w', encoding='utf-8') as f_doc, \
             open(chunk_jsonl_path, 'w', encoding='utf-8') as f_chunk:
             
            for i, rec in enumerate(records, start=1):
                doc_id = rec.get('document_id')
                fn = rec.get('nama_file')
                print(f"[{i}/{len(records)}] Extracting: {doc_id} - {fn[:45]}...", end=" ", flush=True)
                
                res = self.process_document(rec)
                
                if res.get('status') == 'SUCCESS':
                    doc_item = res['doc_item']
                    chunks = res['chunks']
                    
                    f_doc.write(json.dumps(doc_item, ensure_ascii=False) + '\n')
                    for chk in chunks:
                        f_chunk.write(json.dumps(chk, ensure_ascii=False) + '\n')
                        
                    success_count += 1
                    total_chars_extracted += res['char_count']
                    total_chunks_extracted += len(chunks)
                    print(f"DONE ({res['char_count']} chars, {len(chunks)} chunks, {res['elapsed']}s)")
                else:
                    error_count += 1
                    print(f"FAILED ({res.get('error')})")

        total_time = round(time.time() - t_start, 2)
        
        # Buat laporan ringkasan
        report = {
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "catalog_records_processed": len(records),
            "success_count": success_count,
            "error_count": error_count,
            "total_chars_extracted": total_chars_extracted,
            "total_chunks_extracted": total_chunks_extracted,
            "total_time_seconds": total_time,
            "average_time_per_doc": round(total_time / max(1, len(records)), 2),
            "output_paths": {
                "markdown_dir": os.path.abspath(self.md_dir),
                "documents_jsonl": os.path.abspath(doc_jsonl_path),
                "chunks_jsonl": os.path.abspath(chunk_jsonl_path)
            }
        }
        
        report_path = os.path.join(self.logs_dir, "extraction_report.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)

        print("\n" + "="*50)
        print(f"Ekstraksi selesai dalam {total_time} detik.")
        print(f"Sukses: {success_count} dokumen | Gagal: {error_count} dokumen")
        print(f"Total Karakter Teks: {total_chars_extracted:,}")
        print(f"Total Chunks: {total_chunks_extracted:,}")
        print(f"Laporan tersimpan di: {report_path}")
        print("="*50)

        return report

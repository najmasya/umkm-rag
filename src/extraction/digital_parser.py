import os
import re
import pymupdf
import pdfplumber
from bs4 import BeautifulSoup
from typing import List, Dict, Any

class DigitalParser:
    """
    Parser untuk berkas digital native (PDF Teks, HTML, TXT, MD, JSON).
    Dioptimasi untuk performa tinggi serta menjaga struktur hierarki heading,
    paragraf, dan tabel Markdown presisi tinggi.
    """

    @staticmethod
    def table_to_markdown(table: List[List[Any]]) -> str:
        """Mengubah list matriks tabel menjadi tabel Markdown rapi."""
        if not table or len(table) < 2:
            return ""
            
        clean_table = []
        for row in table:
            if not row:
                continue
            clean_row = [re.sub(r'\s+', ' ', str(cell or '')).strip() for cell in row]
            if any(clean_row):
                clean_table.append(clean_row)
                
        if len(clean_table) < 2:
            return ""

        num_cols = max(len(row) for row in clean_table)
        padded_table = [row + [''] * (num_cols - len(row)) for row in clean_table]
        
        headers = padded_table[0]
        header_line = "| " + " | ".join(headers) + " |"
        sep_line = "| " + " | ".join(["---"] * num_cols) + " |"
        
        body_lines = []
        for row in padded_table[1:]:
            body_lines.append("| " + " | ".join(row) + " |")
            
        return "\n" + header_line + "\n" + sep_line + "\n" + "\n".join(body_lines) + "\n"

    @classmethod
    def parse_pdf_digital(cls, pdf_path: str) -> List[Dict[str, Any]]:
        """
        Mengekstrak PDF digital lapis teks dengan deteksi tabel cerdas (PyMuPDF + pdfplumber selective).
        - PyMuPDF mengekstrak teks ultra-fast (sub-detik per dokumen).
        - Untuk dokumen pengupahan (UMR/UMP/UMK) dan regulasi bertarget,
          pdfplumber dipanggil spesifik pada halaman tabel untuk merekonstruksi tabel menjadi Markdown table | ... |.
        """
        pages_data = []

        try:
            doc = pymupdf.open(pdf_path)
            total_pages = len(doc)
            norm_path = pdf_path.replace('\\', '/').lower()
            is_targeted = ("pengupahan" in norm_path) or ("umk" in norm_path) or ("ump" in norm_path) or (total_pages <= 30)

            candidate_pages = []
            page_texts_pymupdf = []
            
            for idx, page in enumerate(doc, start=1):
                txt = page.get_text("text").strip()
                page_texts_pymupdf.append(txt)
                
                if is_targeted:
                    if re.search(r'\b(Lampiran|Tabel|Daftar|Upah Minimum|Besaran|Tarif|KBLI|Sektor)\b', txt, re.I):
                        if len(candidate_pages) < 15:
                            candidate_pages.append(idx)
            doc.close()

            tables_by_page = {}
            if candidate_pages:
                try:
                    with pdfplumber.open(pdf_path) as pdf:
                        for p_num in candidate_pages:
                            if p_num <= len(pdf.pages):
                                p = pdf.pages[p_num - 1]
                                tables = p.find_tables()
                                if tables:
                                    md_tables = []
                                    for t in tables:
                                        raw_rows = t.extract()
                                        if not raw_rows or len(raw_rows) < 2:
                                            continue
                                        clean_rows = []
                                        for r in raw_rows:
                                            if not r or not any(r):
                                                continue
                                            clean_rows.append([re.sub(r'\s+', ' ', str(cell or '')).strip() for cell in r])
                                        if len(clean_rows) >= 2:
                                            md_tbl = cls.table_to_markdown(clean_rows)
                                            if md_tbl:
                                                md_tables.append((t.bbox[1], md_tbl.strip()))

                                    if md_tables:
                                        first_tbl_top = min(t.bbox[1] for t in tables)
                                        last_tbl_bot = max(t.bbox[3] for t in tables)

                                        top_text = (p.crop((0, 0, p.width, first_tbl_top)).extract_text() or "").strip()
                                        bot_text = (p.crop((0, last_tbl_bot, p.width, p.height)).extract_text() or "").strip()

                                        page_parts = []
                                        if top_text:
                                            page_parts.append(top_text)
                                        for _, md_tbl in md_tables:
                                            page_parts.append(md_tbl)
                                        if bot_text:
                                            page_parts.append(bot_text)

                                        tables_by_page[p_num] = "\n\n".join(page_parts).strip()
                except Exception:
                    pass

            for idx, txt in enumerate(page_texts_pymupdf, start=1):
                if idx in tables_by_page:
                    final_text = tables_by_page[idx]
                    has_tbl = True
                    method = "PDFPLUMBER_TABLE_AWARE"
                else:
                    final_text = txt
                    has_tbl = False
                    method = "PYMUPDF_DIGITAL_FAST"

                pages_data.append({
                    "page_number": idx,
                    "text": final_text,
                    "char_count": len(final_text),
                    "has_table": has_tbl,
                    "method": method
                })

        except Exception:
            doc = pymupdf.open(pdf_path)
            for idx, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                pages_data.append({
                    "page_number": idx,
                    "text": text,
                    "char_count": len(text),
                    "has_table": False,
                    "method": "PYMUPDF_FALLBACK"
                })
            doc.close()

        return pages_data

    @classmethod
    def parse_html(cls, html_path: str) -> Dict[str, Any]:
        """
        Mengekstrak file HTML menjadi teks Markdown bersih.
        Menghapus elemen navigasi, skrip, dan footer, serta menjaga tabel HTML.
        """
        with open(html_path, 'r', encoding='utf-8', errors='ignore') as f:
            raw_html = f.read()

        soup = BeautifulSoup(raw_html, 'html.parser')

        # Buang tag sampah
        for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'noscript', 'meta', 'link']):
            tag.decompose()

        # Ubah tabel HTML ke Markdown tabel
        for table_tag in soup.find_all('table'):
            rows = []
            for tr in table_tag.find_all('tr'):
                cells = [td.get_text(separator=' ', strip=True) for td in tr.find_all(['th', 'td'])]
                if any(cells):
                    rows.append(cells)
            md_table = cls.table_to_markdown(rows)
            if md_table:
                table_tag.replace_with(soup.new_string(md_table))

        # Format Heading
        for i in range(1, 7):
            for h in soup.find_all(f'h{i}'):
                prefix = '#' * i
                h_text = h.get_text(strip=True)
                h.replace_with(soup.new_string(f"\n\n{prefix} {h_text}\n\n"))

        # Ambil teks bersih
        text = soup.get_text(separator='\n')
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        cleaned_text = '\n'.join(lines)
        cleaned_text = re.sub(r'\n{3,}', '\n\n', cleaned_text)

        return {
            "page_number": 1,
            "text": cleaned_text,
            "char_count": len(cleaned_text),
            "has_table": '| --- |' in cleaned_text,
            "method": "BEAUTIFULSOUP_HTML"
        }

    @staticmethod
    def parse_plaintext(filepath: str) -> Dict[str, Any]:
        """Mengekstrak file .txt, .md, atau .json."""
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        ext = os.path.splitext(filepath)[1].lower()
        return {
            "page_number": 1,
            "text": content.strip(),
            "char_count": len(content.strip()),
            "has_table": '| --- |' in content,
            "method": f"PLAINTEXT_{ext[1:].upper()}"
        }

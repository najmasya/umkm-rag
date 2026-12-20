import re
from typing import List, Dict, Any

class LegalStructureParser:
    """
    Parser dan penata struktur regulasi/dokumen kebijakan Indonesia.
    Mengoreksi kesalahan OCR umum (typo angka/huruf pada naskah salinan hukum),
    menormalisasi hierarki BAB, Bagian, Paragraf, Pasal, Ayat, dan Tabel.
    """

    @staticmethod
    def clean_text(text: str) -> str:
        """Membersihkan noise umum dokumen scan/PDF serta mengoreksi typo hukum."""
        if not text:
            return ""

        # 1. Koreksi typo tahun OCR bawaan dokumen (O -> 0, I -> 1)
        text = re.sub(r'\b2O2([0-9IO])\b', lambda m: '202' + ('1' if m.group(1) in '1I' else ('0' if m.group(1) in '0O' else m.group(1))), text)
        text = re.sub(r'\b2O1([0-9IO])\b', lambda m: '201' + ('1' if m.group(1) in '1I' else ('0' if m.group(1) in '0O' else m.group(1))), text)
        text = re.sub(r'\bI9([0-9]{2})\b', r'19\1', text)
        text = re.sub(r'\bTAHUN\s+2O([0-9]{2})\b', r'TAHUN 20\1', text)

        # 2. Koreksi spasi nama jabatan / instansi
        text = re.sub(r'\bPRE\s*S\s*I\s*D\s*E\s*N\b', 'PRESIDEN', text)
        text = re.sub(r'\bUndang\s*-\s*Undang\b', 'Undang-Undang', text, flags=re.I)
        text = re.sub(r'\bPeraturan\s+Per\s*-\s*undang\s*-\s*undangan\b', 'Peraturan Perundang-undangan', text, flags=re.I)

        # 3. Hapus garis bawah acak / underline scan (misal "beberapa_ kali")
        text = re.sub(r'\s*_+(\s*)', r' \1', text)

        # 4. Koreksi pemenggalan kata di akhir baris (hyphenation wrap)
        text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)

        # 5. Normalisasi nomor pasal & ayat OCR (misal "Pasal I" -> "Pasal 1", "ayat (l)" -> "ayat (1)")
        text = re.sub(r'\bPasal\s+[Il]\b', 'Pasal 1', text)
        text = re.sub(r'\bayat\s+\([lI]\)', 'ayat (1)', text)

        # 6. Hapus karakter kontrol non-printable
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)

        # 7. Normalisasi spasi dan baris
        lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in text.split('\n')]
        cleaned = '\n'.join(lines)
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
        return cleaned.strip()

    @staticmethod
    def format_headings(text: str) -> str:
        """
        Mengubah teks regulasi menjadi berhierarki Markdown yang akurat.
        Hanya menandai heading Pasal jika berdiri sendiri pada barisnya (bukan kutipan pasal dalam kalimat).
        """
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            stripped = line.strip()
            # Deteksi BAB (misal: BAB I KETENTUAN UMUM)
            if re.match(r'^BAB\s+[IVXLCDM]+\b.*$', stripped, re.I):
                formatted_lines.append(f"\n## {stripped}")
            # Deteksi Bagian (misal: Bagian Kesatu)
            elif re.match(r'^Bagian\s+(?:Kesatu|Kedua|Ketiga|Keempat|Kelima|Keenam|Ketujuh|Kedelapan|Kesembilan|Kesepuluh|[A-Z]+)\b.*$', stripped, re.I):
                formatted_lines.append(f"\n### {stripped}")
            # Deteksi Paragraf Regulasi (misal: Paragraf 1)
            elif re.match(r'^Paragraf\s+\d+\b.*$', stripped, re.I):
                formatted_lines.append(f"\n#### {stripped}")
            # Deteksi Pasal - HANYA jika baris itu benar-benar judul pasal tunggal!
            # Contoh: "Pasal 1", "Pasal 12", "Pasal I"
            elif re.match(r'^Pasal\s+(?:\d+|[IVXLCDM]+)\s*$', stripped, re.I):
                formatted_lines.append(f"\n##### {stripped}")
            # Deteksi Diktum / Struktur Pembuka
            elif re.match(r'^(?:MENIMBANG|MENGINGAT|MEMUTUSKAN|MENETAPKAN):?$', stripped, re.I):
                formatted_lines.append(f"\n### {stripped.upper()}")
            else:
                formatted_lines.append(line)
                
        return '\n'.join(formatted_lines)

    @classmethod
    def chunk_by_structure(cls, text: str, doc_metadata: Dict[str, Any], max_chunk_tokens: int = 500) -> List[Dict[str, Any]]:
        """
        Memotong teks menjadi chunk terstruktur berbasis Pasal / Bagian (Heading-Aware).
        Sesuai spesifikasi eksperimen A1 di NLP_IR.pdf.
        """
        chunks = []
        cleaned = cls.clean_text(text)
        
        sections = re.split(r'(?=\n(?:##\s+BAB|#####\s+Pasal)\b)', '\n' + cleaned)
        
        current_bab = "Pembukaan / Umum"
        chunk_idx = 1
        doc_id = doc_metadata.get('document_id', 'DOC-UNK')
        doc_title = doc_metadata.get('document_title', 'Dokumen')
        
        for sec in sections:
            sec_clean = sec.strip()
            if not sec_clean:
                continue
                
            bab_match = re.search(r'##\s*(BAB\s+[IVXLCDM]+[^\n]*)', sec_clean, re.I)
            if bab_match:
                current_bab = bab_match.group(1).strip()

            pasal_match = re.search(r'#####\s*(Pasal\s+(?:\d+|[IVXLCDM]+))', sec_clean, re.I)
            current_pasal = pasal_match.group(1).strip() if pasal_match else None
            
            if current_pasal:
                heading_path = f"{doc_title} > {current_bab} > {current_pasal}"
            else:
                heading_path = f"{doc_title} > {current_bab}"
                
            words = sec_clean.split()
            approx_tokens = len(words)
            
            if approx_tokens <= max_chunk_tokens:
                chunks.append({
                    "chunk_id": f"{doc_id}_C{chunk_idx:04d}",
                    "doc_id": doc_id,
                    "document_title": doc_title,
                    "heading_path": heading_path,
                    "content": sec_clean,
                    "token_estimate": approx_tokens,
                    "topic": doc_metadata.get('topic'),
                    "status_hukum": doc_metadata.get('document_status', 'BERLAKU'),
                    "effective_date": doc_metadata.get('effective_date'),
                    "publication_year": doc_metadata.get('publication_year'),
                    "source_path": doc_metadata.get('local_file_path')
                })
                chunk_idx += 1
            else:
                paragraphs = sec_clean.split('\n\n')
                buf = []
                buf_words = 0
                sub_idx = 1
                for p in paragraphs:
                    p_w = len(p.split())
                    if buf_words + p_w > max_chunk_tokens and buf:
                        sub_text = '\n\n'.join(buf).strip()
                        chunks.append({
                            "chunk_id": f"{doc_id}_C{chunk_idx:04d}_{sub_idx}",
                            "doc_id": doc_id,
                            "document_title": doc_title,
                            "heading_path": heading_path,
                            "content": sub_text,
                            "token_estimate": len(sub_text.split()),
                            "topic": doc_metadata.get('topic'),
                            "status_hukum": doc_metadata.get('document_status', 'BERLAKU'),
                            "effective_date": doc_metadata.get('effective_date'),
                            "publication_year": doc_metadata.get('publication_year'),
                            "source_path": doc_metadata.get('local_file_path')
                        })
                        sub_idx += 1
                        buf = [p]
                        buf_words = p_w
                    else:
                        buf.append(p)
                        buf_words += p_w
                        
                if buf:
                    sub_text = '\n\n'.join(buf).strip()
                    chunks.append({
                        "chunk_id": f"{doc_id}_C{chunk_idx:04d}_{sub_idx}",
                        "doc_id": doc_id,
                        "document_title": doc_title,
                        "heading_path": heading_path,
                        "content": sub_text,
                        "token_estimate": len(sub_text.split()),
                        "topic": doc_metadata.get('topic'),
                        "status_hukum": doc_metadata.get('document_status', 'BERLAKU'),
                        "effective_date": doc_metadata.get('effective_date'),
                        "publication_year": doc_metadata.get('publication_year'),
                        "source_path": doc_metadata.get('local_file_path')
                    })
                chunk_idx += 1
                
        return chunks

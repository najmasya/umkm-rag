import os
import io
import pymupdf
import pytesseract
from PIL import Image, ImageEnhance
from typing import List, Dict, Any, Tuple

# Konfigurasi path Tesseract di Windows
TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(TESSERACT_EXE):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE

class OCREngine:
    """
    Mesin OCR presisi tinggi untuk dokumen regulasi/kebijakan Indonesia.
    Menggunakan in-memory high-DPI rendering, pre-processing kontras,
    dan model bahasa bahasa Indonesia + Inggris (ind+eng).
    """

    def __init__(self, dpi: int = 300, lang: str = "ind+eng"):
        self.dpi = dpi
        self.lang = lang

    def preprocess_image(self, img: Image.Image) -> Image.Image:
        """Pra-pemrosesan citra untuk meningkatkan kontras teks regulasi terhadap stempel/bayangan."""
        # Konversi ke Grayscale
        gray = img.convert('L')
        # Tingkatkan kontras untuk menonjolkan huruf hitam di atas latar putih
        enhancer = ImageEnhance.Contrast(gray)
        enhanced = enhancer.enhance(1.8)
        return enhanced

    def ocr_page(self, page: pymupdf.Page) -> Tuple[str, int]:
        """Menjalankan OCR pada satu halaman PDF."""
        # Render ke pixmap 300 DPI
        pix = page.get_pixmap(dpi=self.dpi)
        img_bytes = pix.tobytes("png")
        
        # Load ke PIL in-memory
        img = Image.open(io.BytesIO(img_bytes))
        proc_img = self.preprocess_image(img)
        
        # Ekstraksi via Tesseract dengan konfigurasi layout
        # --oem 1: LSTM neural net mode
        # --psm 1: Automatic page segmentation with OSD (Orientation and Script Detection)
        config = "--oem 1 --psm 1"
        try:
            text = pytesseract.image_to_string(proc_img, lang=self.lang, config=config)
        except Exception:
            # Fallback ke PSM standar jika PSM 1 gagal
            text = pytesseract.image_to_string(proc_img, lang=self.lang)
            
        return text.strip(), len(text.strip())

    def process_pdf(self, pdf_path: str, force_ocr_all: bool = False) -> List[Dict[str, Any]]:
        """
        Memproses seluruh halaman PDF.
        Secara cerdas mengecek apakah halaman sudah memiliki teks digital:
        - Jika halaman sudah punya teks digital (>40 char), gunakan teks digital (presisi 100%).
        - Jika halaman berupa scan/kosong, jalankan OCR.
        """
        results = []
        doc = pymupdf.open(pdf_path)
        
        for idx, page in enumerate(doc, start=1):
            digital_text = page.get_text().strip()
            
            if not force_ocr_all and len(digital_text) > 40:
                # Sudah ada teks digital
                results.append({
                    "page_number": idx,
                    "text": digital_text,
                    "char_count": len(digital_text),
                    "method": "DIGITAL_NATIVE"
                })
            else:
                # Butuh OCR
                ocr_text, c_count = self.ocr_page(page)
                results.append({
                    "page_number": idx,
                    "text": ocr_text,
                    "char_count": c_count,
                    "method": "OCR_TESSERACT_IND"
                })
                
        doc.close()
        return results

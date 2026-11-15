# Integrated UMKM Intelligence System

Prototipe sistem berbasis LLM dan Retrieval-Augmented Generation (RAG) untuk membantu UMKM makanan dan minuman di Indonesia memahami legalitas usaha, perizinan produk, sertifikasi halal, ketentuan label, perpajakan, dan administrasi bisnis.

> Sistem ini memberi informasi dan analisis kesiapan awal. Sistem bukan pengganti OSS, BPOM, BPJPH, atau DJP, tidak mengajukan izin, dan tidak menjamin persetujuan regulator.

## 1. Fitur dan cakupan

Enam domain pengetahuan:
1. Legalitas usaha dan OSS
2. Perizinan produk / BPOM
3. Sertifikasi halal
4. Label pangan
5. Perpajakan UMKM
6. Administrasi bisnis

Alur utama:
`Dokumen resmi → ingestion → ekstraksi teks & metadata → cleaning/chunking → embedding → vector store → retrieval → LLM → pemeriksaan evidence/sitasi → jawaban dan readiness checklist → Streamlit`

Profil UMKM berfungsi sebagai konteks jawaban, bukan sebagai bukti regulasi. Jika informasi profil belum cukup atau evidence tidak ditemukan, aplikasi harus meminta klarifikasi atau menyatakan keterbatasan.

## 2. Struktur repository

```text
integrated-umkm-intelligence/
├── data/
│   ├── raw/
│   │   ├── oss_legalitas/
│   │   ├── bpom/
│   │   ├── halal/
│   │   ├── labeling/
│   │   ├── taxation/
│   │   └── business_admin/
│   ├── extracted/
│   ├── processed/
│   └── benchmark/
├── vectorstore/
├── notebooks/
├── src/
│   ├── ingestion/
│   ├── processing/
│   ├── retrieval/
│   ├── rag/
│   ├── profile/
│   ├── readiness/
│   ├── evaluation/
│   └── database/
├── app/
│   ├── streamlit_app.py
│   └── pages/
├── sql/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 3. Persyaratan

- Python 3.11 (disarankan)
- Git
- Akun/API key provider LLM yang dipilih tim
- Koneksi internet saat instalasi dependency dan mengunduh model embedding pertama kali

## 4. Instalasi lokal

### macOS / Linux

```bash
git clone <URL_REPOSITORY_GITHUB>
cd integrated-umkm-intelligence

python3.11 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env
```

### Windows PowerShell

```powershell
git clone <URL_REPOSITORY_GITHUB>
cd integrated-umkm-intelligence

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

Copy-Item .env.example .env
```

Edit `.env`, lalu isi `OPENAI_API_KEY` dan `OPENAI_MODEL` sesuai model yang benar-benar tersedia pada akun/provider tim. Jangan mengisi secret di file Python atau mengunggah `.env` ke GitHub.

> Catatan: `requirements.txt` memasang library fondasi. Model embedding `sentence-transformers` dapat mengunduh bobot model saat pertama kali digunakan. Instalasi `chromadb` dan `sentence-transformers` bisa memerlukan waktu dan ruang disk.

## 5. Menjalankan aplikasi

Setelah file `app/streamlit_app.py` dibuat/diimplementasikan:

```bash
streamlit run app/streamlit_app.py
```

Streamlit biasanya membuka aplikasi di `http://localhost:8501`.

Pada starter repository ini, file aplikasi utama belum diimplementasikan. Perintah di atas menjadi entry point yang akan digunakan setelah tim menyelesaikan halaman dan integrasi pipeline.

## 6. Menyiapkan corpus

Masukkan dokumen sumber yang telah dikurasi ke subfolder `data/raw/` sesuai domain. Contoh:

- `data/raw/oss_legalitas/`
- `data/raw/bpom/`
- `data/raw/halal/`
- `data/raw/labeling/`
- `data/raw/taxation/`
- `data/raw/business_admin/`

Isi `docs/source_inventory.csv` untuk mencatat minimal:
`document_id`, `title`, `institution`, `document_type`, `domain`, `document_number`, `published_date`, `effective_date`, `status`, `source_url`, `accessed_at`, `file_path`, dan `supersedes_document_id` jika diketahui.

Jaga keterlacakan setiap chunk ke dokumen sumber dan halaman/section asal. Periksa status serta tanggal berlaku dokumen; jangan mencampur regulasi lama dan baru tanpa penanda.

## 7. Pengujian

Jalankan unit test:

```bash
pytest -q
```

Pemeriksaan style:

```bash
ruff check .
```

Catat konfigurasi dan hasil evaluasi di `docs/evaluation_report.md`. Untuk evaluasi retrieval, gunakan pertanyaan benchmark dengan expected source IDs; laporkan metrik seperti Recall@K dan MRR sesuai rancangan eksperimen tim.

## 8. Alur kerja Git dan push ke GitHub

Jika repository GitHub sudah dibuat:

```bash
git init
git add .
git status
git commit -m "chore: initialize UMKM intelligence project structure"
git branch -M main
git remote add origin <URL_REPOSITORY_GITHUB>
git push -u origin main
```

Jika repository sudah di-clone, tidak perlu menjalankan `git init` atau menambahkan remote lagi. Cukup:

```bash
git add .
git commit -m "chore: add project scaffold"
git push
```

Sebelum commit, periksa:

```bash
git status --short
```

Pastikan `.env`, dokumen internal/sensitif, file database, dan index vector lokal tidak ikut ter-stage.

## 9. Kolaborasi tim

- Buat branch per fitur, misalnya `feature/ingestion`, `feature/rag`, `feature/streamlit-ui`, dan `feature/evaluation`.
- Sepakati format metadata dan skema chunk sebelum tiap anggota membuat pipeline sendiri.
- Jangan mengubah nama field metadata tanpa koordinasi.
- Lakukan integrasi bertahap sejak minggu pertama.
- Commit perubahan kecil dengan pesan yang menjelaskan pekerjaan.

## 10. Catatan keamanan, data, dan batasan

- Jangan commit API key, credential, `.env`, atau data pribadi pemilik usaha.
- Pastikan dokumen yang dikumpulkan boleh disimpan dan diproses untuk kebutuhan proyek; cantumkan sumber dan tanggal akses.
- Jangan menyebut status checklist sebagai “compliant”, “approved”, atau keputusan resmi. Gunakan status seperti `Ready to review`, `Needs preparation`, `Need more information`, `Not assessed`, dan `Verify with authority`.
- Sistem harus menyertakan sumber untuk klaim regulasi dan mengakui jika evidence tidak cukup.
- Laporkan jumlah dokumen, chunk, benchmark, serta hasil evaluasi aktual; jangan mengklaim mencapai target jika belum.

## 11. Langkah implementasi berikutnya

1. Sepakati provider LLM, model, embedding, dan Chroma bersama tim.
2. Implementasikan ingestion dan metadata.
3. Implementasikan ekstraksi, cleaning, dan chunking.
4. Bangun vector index dan baseline RAG.
5. Tambahkan hybrid retrieval/metadata filtering bila baseline stabil.
6. Integrasikan profil UMKM dan readiness checklist.
7. Bangun dashboard Streamlit.
8. Siapkan benchmark, evaluasi, dan dokumentasi batasan.

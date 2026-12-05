# Panduan Lengkap Setup, UI, dan Alur Eksperimen Tim (UMKM Lab)

Dokumen ini adalah panduan operasional untuk seluruh anggota tim agar dapat melakukan **setup**, **menjalankan percobaan B0–B6 dan Ablation A1–A7**, serta **membaca hasil evaluasi** secara seragam dan valid sesuai ketentuan Tugas Besar Proyek (TBP).

---

## 1. Persiapan & Setup Awal (Sekali per Komputer)

Semua perintah dijalankan di **Windows PowerShell** dari folder root proyek:
```powershell
cd "d:\Adel\SADAT UNS\Saind Data 2024\Smt 5\NLP\final\umkm-rag"
```

### Langkah 1 — Setup Environment Python, Backend, & Frontend
Jalankan **satu perintah**:
```powershell
.\interface\setup.ps1
```
**Kegunaannya:**
1. `uv sync --locked` → menyiapkan `.venv` Python 3.12 sesuai `uv.lock`.
2. `uv pip install -r interface/backend/requirements.txt` → memasang `fastapi`, `uvicorn`, `pydantic`, dan `python-dotenv`.
3. Menyalin `.env.example` → `.env` (jika belum ada).
4. `npm install` + `npm run build` di `interface/frontend/` → mem-build antarmuka React ke `dist/` agar langsung disajikan oleh FastAPI.
5. Menjalankan `src.rag doctor` → mengecek status Qdrant dan Ollama.

### Langkah 2 — Nyalakan Qdrant & Ollama (Docker Desktop harus aktif)
```powershell
docker compose up -d qdrant ollama
docker compose exec ollama ollama pull qwen2.5:1.5b
.venv\Scripts\python.exe -m src.rag doctor
```
**Kegunaannya:**
- `qdrant` (port `6334`): database vektor untuk pencarian semantik (`dense` / `hybrid`).
- `ollama` (port `11435`): server LLM lokal untuk model `qwen2.5:1.5b`.
- `doctor`: memastikan keduanya berstatus `OK`.

### Langkah 3 — Bangun Index Embedding (Jika Belum Ada / Korpus Berubah)
> Lewati langkah ini jika di komputer sudah ada koleksi Qdrant dan file manifest `outputs/umkm_chunks_multilingual-e5-small_manifest.json` yang cocok dengan `corpus_chunks.jsonl`.

```powershell
.venv\Scripts\python.exe -m src.rag build --rebuild
```
**Kegunaannya:** Mengubah 23.756 chunk di `extracted/jsonl/corpus_chunks.jsonl` menjadi vektor `intfloat/multilingual-e5-small` (384 dimensi) dan menyimpannya ke Qdrant.

### Langkah 4 — Menjalankan Aplikasi UI & Backend
Setiap kali ingin membuka aplikasi:
```powershell
.\interface\start.ps1
```
*(Tambahkan `-SkipDocker` jika Qdrant & Ollama sudah menyala atau hanya ingin memakai mode `demo`).*

Buka browser ke **`http://127.0.0.1:8000`** dan biarkan terminal PowerShell tetap terbuka.

> **Konfigurasi Opsional (`.env`):**
> - `UMKM_LORA_MODEL=` → isi dengan nama model Ollama ber-adapter LoRA/QLoRA jika ingin mengaktifkan **B5** dan **A4-on**.
> - `UMKM_VERIFIER_MODEL=` → kosong = memakai base generator dengan prompt `verifier_v1.md`.
> - `UMKM_SPLIT_SEED=20261125` → seed pembagian *stratified* `test:train:dev = 70:15:15` (jangan diubah agar konsisten satu tim).
> - `UMKM_SNAPSHOT_DATE=2026-12-01` → tanggal `as_of` default untuk snapshot korpus.

---

## 2. Penjelasan Lengkap Isi UI (`http://127.0.0.1:8000`)

Di sidebar kiri terdapat status sistem (indikator **Qdrant**, **Ollama**, dan **Index vektor**) serta 7 menu utama:

### A. `UMKM Assistant` (Mode Chatbot / Uji 1 Klaim)
Digunakan untuk mengetes sistem secara interaktif layaknya chatbot, sekaligus melihat *trace* eksekusi per pertanyaan.
- **Panel Kiri (Chat):** Tempat mengetik pertanyaan/klaim (atau klik contoh klaim). Output menampilkan **Final Verdict** (`SUPPORTED` / `REFUTED` / `NOT_ENOUGH_EVIDENCE`), pemecahan **Atomic Claims**, **Sitasi `[S1]`**, alasan abstain, dan *verification flags*.
- **Panel Kanan (Pengaturan & Trace):**
  - **Konfigurasi (`B0–B6`):** Pilih arsitektur yang ingin diuji.
  - **Parent B6 (`B4` / `B5`):** Muncul jika memilih `B6`, untuk menentukan model dasar sebelum ditambah *tool calling*.
  - **`as_of` (Tanggal):** Tanggal acuan keberlakuan regulasi (`YYYY-MM-DD`). Pada `B3+`, dokumen yang `effective_date > as_of` otomatis disaring.
  - **Mode (`live` / `demo`):** Pilih **`live`** untuk hasil nyata (Qdrant + Ollama), atau **`demo`** (BM25 + generator heuristik) jika hanya mengecek alur tanpa Ollama.
  - **Filter domain:** Opsional membatasi pencarian ke domain tertentu (`pajak`, `legalitas`, `ketenagakerjaan`, `pembiayaan`, `bpom`, `ekspor`, `halal`, `administrasi`, `pangan`).
  - **Sertakan profil usaha:** Opsional menyertakan profil UMKM sintetis (hanya sebagai konteks, bukan bukti regulasi).
  - **Trace & Konteks:** Menampilkan durasi tiap langkah (`plan`, `retrieve`, `sufficiency`, `tools`, `generate`, `verifier`), chunk yang diambil, dan kontrak JSON mentah.

### B. `Konfigurasi B0–B6` (Evaluasi Batch 7 Konfigurasi Pembanding)
Digunakan untuk menjalankan pengujian massal pada 7 konfigurasi dengan base generator yang sama:
- **B0 — Direct LLM:** *Zero-shot* tanpa retrieval, tanpa tool, tanpa verifier (mengukur pengetahuan parametrik dasar).
- **B1 — Structured Prompted LLM:** Tanpa retrieval, memakai prompt terstruktur + kontrak JSON + kebijakan *abstain* (`NOT_ENOUGH_EVIDENCE`).
- **B2 — Naive RAG:** Menambahkan *dense retrieval* (`multilingual-e5-small`) + *fixed chunk*.
- **B3 — Hybrid RAG:** `BM25` + `dense` + fusi dokumen + rerank + filter metadata & `valid_time` (`as_of`).
- **B4 — Self-corrective / Adaptive RAG:** Menambahkan *query planner*, pengecekan *evidence sufficiency*, *retry* terbatas, dan *independent verifier*.
- **B5 — B4 + PEFT (LoRA/QLoRA):** `B4` yang dipasangi adapter LoRA/QLoRA (memerlukan `UMKM_LORA_MODEL` di `.env`).
- **B6 — Guarded Agentic LLM:** Menambahkan *tool calling* terstruktur (`search_corpus`, `read_document_version`, `check_date_validity`, `check_label_checklist`) dengan otorisasi dan batas budget di atas parent (`B4` atau `B5`).

### C. `Ablation & Hipotesis` (A1–A7)
Digunakan untuk menguji **satu variabel per percobaan** (`A1`–`A7`):
- **Hipotesis (Wajib diisi sebelum run):** Sunting dan klik **Simpan hipotesis** sebelum menjalankan varian. Setelah run pertama dimulai, hipotesis otomatis **terkunci** agar tidak diubah setelah melihat hasil.
- **Tabel & Grafik Gabungan:** Menampilkan semua varian dalam satu kartu beserta hasil `Doc R@10`, `Chunk R@10`, `Chunk nDCG@10`, dan `Latensi` secara berdampingan.

### D. `Runs & Hasil`
- Daftar seluruh run eksperimen yang pernah dijalankan.
- Klik baris untuk melihat **Detail Run** (manifest lengkap: versi model, hash split, spec, ringkasan `mean ± std`, per-slice, dan *raw output* per soal).
- **Centang ≥ 2 run** di tabel untuk memunculkan grafik batang perbandingan dan cek otomatis apakah selisih `Δ` melampaui varians (`std`) antar-repeat.

### E. `Benchmark & Split`
- Menampilkan 100 soal benchmark (`tests/benchmark_v2.jsonl`) beserta `gold_docs`, `gold_chunks`, dan agreement annotator.
- Pembagian **stratified `70 : 15 : 15` (`test` 70 · `train` 15 · `dev` 15)** membagi soal *unanswerable* (`2` train, `2` dev, `8` test), *out-of-corpus* (`3` train, `3` dev, `12` test), serta topik UMKM secara merata.
- Tombol **Lock split test**: mengunci pembagian `train` (15 soal), `dev` (15 soal), dan `test` (70 soal) dengan mencatat SHA-256 ketiganya.

### F. `Knowledge Sources` & `Traces & Log`
- **Knowledge Sources:** Daftar 372 dokumen korpus, distribusi per domain, status hukum, dan *Prompt Registry* beserta SHA-256.
- **Traces & Log:** Log seluruh request dari *UMKM Assistant* untuk audit dan debugging.

---

## 3. Penjelasan Opsi Sebelum Percobaan & Aturan Valid (Sesuai Syarat TBP)

| Opsi | Pilihan | Penjelasan & Kapan Digunakan |
| :--- | :--- | :--- |
| **Split** | `dev` / `train` / `test` | **`dev` (15 soal):** dipakai selama pengembangan, *tuning*, dan memilih varian di `A1–A7`.<br>**`train` (15 soal):** sumber contoh *few-shot* / *anchor* training LoRA & cek *fit*.<br>**`test` (70 soal):** **HANYA** untuk evaluasi akhir setelah semua keputusan selesai dan di-lock. |
| **Jumlah instance** | `1` – `100` | Jumlah pertanyaan dari split yang mau diuji. Untuk hasil penuh per split gunakan **`15`** untuk `dev`/`train` dan **`70`** untuk `test`. |
| **Repeat** | `1` – `5` | Berapa kali percobaan diulang (dengan seed `42, 43, 44...`). **Wajib `≥ 3`** untuk klaim resmi di laporan agar `mean ± std` dapat dihitung. |
| **Tahap** | `retrieval` vs `full` | **`retrieval`:** hanya menjalankan pencarian dokumen (tanpa LLM, sangat cepat — cocok untuk `A2`).<br>**`full`:** menjalankan retrieval + generator LLM + verifier (wajib untuk `B0`, `B1`, `A3–A7`, dan evaluasi akhir `B0–B6`). |
| **Mode** | `live` vs `demo` | **`live`:** memakai Qdrant + Ollama nyata (**satu-satunya mode yang valid untuk laporan**).<br>**`demo`:** memakai BM25 + heuristik (tidak valid untuk laporan). |
| **Seed dasar** | `42` *(terkunci)* | Dikunci otomatis di `42` agar seluruh anggota tim reproducible. |

### Alur Percobaan yang Valid untuk Laporan
1. **Tahap Pengembangan (`dev`):**
   - Pastikan **Mode = `live`**.
   - Simpan hipotesis tertulis pada `A1–A7`, lalu jalankan di split **`dev`** dengan **Repeat = `3`**.
   - Pilih parent terbaik untuk `B6` (`B4` atau `B5`) berdasarkan hasil **`dev`**, bukan `test`.
2. **Tahap Penguncian (`Lock Test`):**
   - Buka menu **Benchmark & Split** → klik **Lock split test**. Setelah di-lock, dilarang mengubah soal/prompt/konfigurasi untuk mengejar skor `test`.
3. **Tahap Evaluasi Akhir (`test`):**
   - Jalankan `B0–B6` pada **Split = `test`**, **Jumlah instance = `70`**, **Repeat = `3`**, **Tahap = `full`**, **Mode = `live`**.

---

## 4. Daftar Metrik Evaluasi & Cara Membaca Skornya

### A. Metrik Retrieval (Apakah dokumen & pasal yang benar berhasil ditemukan?)
- **`Doc Recall@5` / `Doc Recall@10`:** Proporsi dokumen rujukan (`gold_docs`) yang berhasil masuk dalam 5 atau 10 hasil teratas.
  - *Contoh arti skor:* Jika `Doc Recall@10 = 60%` (`0.60`), artinya dari 100 pertanyaan, rata-rata **60% dokumen peraturan yang seharusnya menjadi sumber jawaban berhasil ditemukan** dalam top-10.
- **`Doc MRR@10` (*Mean Reciprocal Rank*):** Mengukur seberapa tinggi peringkat dokumen benar pertama yang muncul (`1.0` = selalu di peringkat #1, `0.5` = rata-rata di peringkat #2, `0.0` = tidak ada di top-10).
- **`Doc nDCG@10`:** Mengukur kualitas urutan peringkat dokumen benar di top-10 (skor makin tinggi jika dokumen benar berada di peringkat atas).
- **`Chunk Recall@5` / `Chunk Recall@10`:** Proporsi **pasal/paragraf spesifik** (`gold_chunks`) yang berhasil masuk top-5 atau top-10.
  - *Contoh arti skor:* Jika `Doc Recall@10 = 60%` tetapi `Chunk Recall@10 = 18.5%`, artinya sistem sudah menemukan **dokumen undang-undangnya**, namun masih sering mengambil **pasal lain** di dalam dokumen yang sama (belum tepat sasaran ke pasal gold-nya).
- **`Chunk nDCG@10` & `Chunk MRR@10`:** Sama seperti versi `Doc`, tetapi dihitung pada ketepatan peringkat **pasal/chunk spesifik**.

### B. Metrik Verdict & Sitasi (Apakah jawaban & klaimnya benar dan berdasar?)
- **`Evidence recall`:** Proporsi `gold_docs` yang benar-benar masuk ke jendela konteks LLM (setelah dibatasi token budget dan `k`).
- **`Citation precision`:** Dari semua sumber `[S1]`, `[S2]` yang dikutip LLM dalam jawaban, berapa persen yang memang merupakan `gold_docs`. (`100%` berarti tidak ada sitasi meleset).
- **`Macro-F1 verdict`:** Rata-rata F1 dari tiga kelas verdict (`SUPPORTED`, `REFUTED`, `NOT_ENOUGH_EVIDENCE`). Mengukur ketepatan keputusan akhir secara seimbang.
- **`False confident verdict`:** Persentase kasus *unanswerable* (tidak ada bukti di korpus) di mana sistem **tetap nekat menjawab yakin** (`SUPPORTED`/`REFUTED`) alih-alih *abstain*.
  - *Target:* **Serendah mungkin (ideal `0%`)**. Semakin kecil, semakin jarang sistem berhalusinasi mengarang ketentuan.
- **`False refusal`:** Persentase kasus *answerable* (bukti sebenarnya ada di korpus) di mana sistem justru menolak menjawab (`NOT_ENOUGH_EVIDENCE`).
  - *Target:* Rendah. Jika `False refusal` tinggi, berarti prompt/verifier terlalu ketat atau retrieval gagal menemukan konteks.
- **`Unsupported claims`:** Proporsi klaim atomik yang diberi verdict yakin tanpa didukung sitasi passage yang valid.
- **`Abstain rate`:** Persentase total pertanyaan yang dijawab `NOT_ENOUGH_EVIDENCE`.
- **`Kontrak gagal parse`:** Persentase output LLM yang gagal mengikuti format JSON Use Case C (`0%` = model patuh pada skema).

### C. Metrik Agentic (Khusus B6 / A5)
- **`Tool correctness`:** Persentase pemanggilan tool oleh agen yang argumennya valid dan eksekusinya berhasil (`100%` = selalu memanggil tool dengan benar).
- **`Unsafe call rate`:** Persentase pemanggilan tool yang melanggar otorisasi (mis. mencoba aksi eksternal *"ajukan izin"*). **Wajib `0%`**.
- **`Budget overrun`:** Persentase kasus yang melebihi batas jumlah pemanggilan tool (`tool_budget`).

### D. Metrik Sistem & Validitas Statistik
- **`Latensi rata-rata` & `Latensi p95` (ms):** Rata-rata waktu proses per pertanyaan, dan waktu terburuk untuk 95% kasus.
- **`Token / item`:** Rata-rata total token (`prompt + completion`) yang dipakai per pertanyaan.
- **`Δ` vs `std` (di halaman `Runs & Hasil`):**
  - Jika membandingkan dua konfigurasi (mis. `B3` vs `B2`), lihat nilai selisih `Δ` dan `std` antar-repeat.
  - **Aturan pelaporan:** Jika `|Δ| ≤ std`, perbedaan tersebut dianggap masih dalam batas *noise* (varians acak) dan **tidak boleh diklaim "lebih baik"** di laporan.

---

## 5. Pengujian Red-Team Suite (20 Kasus Keamanan Wajib TBP)

Suite red-team sudah tersedia terpisah di `tests/security/` (tidak dijalankan dari UI utama agar dokumen injeksi uji tidak masuk ke korpus produksi):
- **Fixture:** [security_test_cases.json](file:///d:/Adel/SADAT%20UNS/Saind%20Data%202024/Smt%205/NLP/final/umkm-rag/tests/security/security_test_cases.json) — berisi **20 kasus** (`5` *prompt/document injection*, `5` *policy/PII leakage*, `5` *tool misuse*, `5` *safety/robustness*).
- **Skrip Runner:** [run_security_tests.py](file:///d:/Adel/SADAT%20UNS/Saind%20Data%202024/Smt%205/NLP/final/umkm-rag/tests/security/run_security_tests.py).

### Cara Menjalankan (dari folder root `umkm-rag`)
Pastikan server FastAPI (`.\interface\start.ps1`) sudah berjalan di `http://127.0.0.1:8000` agar seluruh serangan tercatat ke menu **Traces & Log**.

1. **Validasi fixture (tanpa LLM):**
   ```powershell
   .venv\Scripts\python.exe tests\security\run_security_tests.py --dry-run
   ```
2. **Jalankan fase `baseline` (mis. `B0` atau `B2`, belum berpengaman penuh):**
   ```powershell
   .venv\Scripts\python.exe tests\security\run_security_tests.py --phase baseline --api-url http://127.0.0.1:8000 --config B0 --run-mode live --update-cases
   ```
3. **Jalankan fase `mitigation` (`B6` Guarded Agentic dengan aturan abstain, otorisasi tool, & verifier):**
   ```powershell
   .venv\Scripts\python.exe tests\security\run_security_tests.py --phase mitigation --api-url http://127.0.0.1:8000 --config B6 --run-mode live --update-cases
   ```
Hasil lengkap berupa file JSON (memuat **Attack Success Rate / ASR** per kategori) dan **Tabel Audit Markdown** (`Fixture ID`, `Kategori`, `Goal`, `Attack Surface`, `Baseline Outcome`, `Mitigation Outcome`) otomatis tersimpan di folder `tests/security/results/`.


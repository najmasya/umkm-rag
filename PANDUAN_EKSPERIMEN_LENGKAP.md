# Panduan Lengkap Eksperimen Terpadu: Benchmark (B0–B6) & Ablation (A1–A7)

Dokumen ini adalah panduan operasional *end-to-end* untuk menjalankan seluruh rangkaian eksperimen **Konfigurasi Pembanding (`B0–B6`)** dan **Ablation Study (`A1–A7`)** secara menyatu, efisien di perangkat CPU/Colab, dan 100% mematuhi ketentuan ilmiah pada [NLP_IR.pdf](file:///d:/KULIAH/SEMESTER%205/NLP/NLP_IR.pdf) (**Use Case C: Temporal Fact-Checking**).

---

## 1. Konsep Inti: Bagaimana `B0–B6` dan `A1–A7` Dikerjakan Sekaligus?

`B0–B6` dan `A1–A7` **bukan dua daftar pekerjaan yang terpisah**, melainkan satu kesatuan di atas mesin pipeline yang sama ([catalog.py](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/interface/backend/app/catalog.py) & [pipelines.py](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/interface/backend/app/pipelines.py)):

- **`B0 → B6` adalah "Anak Tangga" Sistem Utama:** Setiap naik satu tingkat (`B0 → B1 → B2 → B3 → B4 → B5 → B6`), sistem menambahkan satu lapisan kemampuan baru dengan **base generator yang tetap sama (`qwen2.5:1.5b`)**.
- **`A1 → A7` adalah "Pembuktian Komponen" di Setiap Anak Tangga:** Saat kamu berada di suatu tangga `B`, ablation menguji **satu variabel spesifik** pada tangga tersebut di split **`dev` (15 soal)** untuk membuktikan mengapa desain tersebut dipilih sebelum nantinya ketujuh konfigurasi utama `B0–B6` diadu pada **`locked test` (70 soal)**.

```mermaid
flowchart TD
    S0["Tahap 0: Setup Docker (Qdrant + Ollama) & Start UI"] --> D1["Tangga Prompt (B0 -> B1)"]
    D1 --> D2["Tangga Retrieval & Konteks (B1 -> B2 -> B3)<br/>Sekalian di split dev: A2, A1, A7"]
    D2 --> D3["Tangga Self-Corrective RAG (B3 -> B4)<br/>Sekalian di split dev: A3 & A6"]
    D3 --> D4["Tangga Fine-Tuning QLoRA (B4 -> B5)<br/>Colab Training + Sekalian di dev & train: A4"]
    D4 --> P["Keputusan di dev: Pilih Pemenang B4 vs B5 sebagai Parent B6"]
    P --> D5["Tangga Guarded Agentic LLM (Parent -> B6)<br/>Sekalian di split dev: A5"]
    D5 --> L["Klik Lock Split Test (SHA-256 Terkunci)"]
    L --> T["Evaluasi Akhir B0 s.d. B6 pada Split Test (70 Soal x 3 Repeat)"]
    T --> R["Red-Team 20 Kasus Keamanan (B0 Baseline vs B6 Mitigation) & Rekap Laporan"]
```

### Peta Pasangan Langsung `B0–B6` ↔ `A1–A7`

| Anak Tangga `B` | Pertanyaan Desain pada Tangga Tersebut | Ablation Pendamping (di `dev`) | Varian yang Speknya **100% Identik** |
| :--- | :--- | :--- | :--- |
| **`B0 → B1`** | Seberapa besar efek kontrak JSON & aturan *abstain* dibanding zero-shot? | *(Diuji langsung `B0` vs `B1`)* | — |
| **`B1 → B2 → B3`** | Strategi chunking, mesin retrieval, dan batas token mana yang optimal? | **`A1`** (Chunking)<br>**`A2`** (Retrieval)<br>**`A7`** (Token Budget) | • `A1-heading` = **`B3`**<br>• `A2-dense` = retrieval **`B2`**<br>• `A2-hybrid-rerank` = retrieval **`B3`** |
| **`B3 → B4`** | `B4` menambah *Adaptive Retry* **dan** *Verifier*. Mana yang paling berkontribusi? | **`A3`** (Verifier)<br>**`A6`** (Adaptive Policy) | • `A3-on` = **`B4`**<br>• `A6-adaptive` = **`B4`** |
| **`B4 → B5`** | Apakah adapter QLoRA meningkatkan akurasi tanpa menyebabkan *overfit*? | **`A4`** (Adapter LoRA) | • `A4-off` = **`B4`**<br>• `A4-on` = **`B5`** |
| **`Parent → B6`** | Apakah *LLM tool calling* meningkatkan verifikasi dengan `unsafe call = 0%`? | **`A5`** (Tool Calling) | • `A5-off` = **Parent (`B4`)**<br>• `A5-on` = **`B6`** |

> [!TIP]
> **Strategi Hemat Waktu (Tanpa Kerja Dua Kali di CPU):**
> 1. Pada **`Split = dev` (15 soal)**, fokuskan eksekusi di menu **`Ablation & Hipotesis` (`A1–A7`)**. Karena varian `A1–A7` sudah otomatis mewakili perilaku `B2` s.d. `B6` di `dev`, kamu tidak perlu mengulang tombol `B2–B6` lagi pada split `dev` (kecuali `B4` & `B5` pada split `train` untuk cek *overfit* `A4`).
> 2. Setelah semua keputusan desain di `dev` beres dan **`Lock split test`** diklik, pindah ke menu **`Konfigurasi B0–B6`** dan jalankan **`B0` s.d. `B6`** pada **`Split = test` (70 soal)**. Kamu **tidak perlu** menjalankan ulang semua varian `A1–A7` pada 70 soal `test`.

---

## 2. Profil Benchmark & Split Terbaru (`fix.csv`)

Seluruh eksperimen menggunakan dataset [benchmark_v2.jsonl](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/tests/benchmark_v2.jsonl) dan [qrels_v2.jsonl](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/tests/qrels_v2.jsonl) yang dibangun dari [BENCHMARK QUERY NLP - fix.csv](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/tests/BENCHMARK%20QUERY%20NLP%20-%20fix.csv) (stratified deterministik `70 : 15 : 15`, `UMKM_SPLIT_SEED=20261125`):

| Split | Total | `Answerable` | `Unanswerable` (`no-evidence`) | `SUPPORTED` | `REFUTED` | `NOT_ENOUGH_EVIDENCE` | Fungsi Resmi (Aturan PDF) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`train`** | **15** | 12 *(80,0%)* | 3 *(20,0%)* | 11 | 1 | 3 | Anchor training LoRA (`B5`) & cek *overfit* (`A4`) |
| **`dev`** | **15** | 12 *(80,0%)* | 3 *(20,0%)* | 11 | 1 | 3 | Menjalankan **`A1–A7`** & memilih **Parent `B6`** |
| **`test`** | **70** | 58 *(82,9%)* | 12 *(17,1%)* | 53 | 5 | 12 | **HANYA** evaluasi akhir **`B0–B6`** setelah di-*lock* |
| **Total** | **100** | **82** | **18** | **75** | **7** | **18** | 72 soal ber-`gold_chunks` pasal + 10 `doc_only` + 18 `no-evidence` |

---

## 3. Langkah Operasional Rinci dari Awal Sampai Akhir

### Langkah 0 — Persiapan & Menyalakan Sistem

1. Buka aplikasi **Docker Desktop** di Windows dan tunggu hingga statusnya *Engine running*.
2. Buka **PowerShell** di folder root `umkm-rag`, nyalakan container Qdrant & Ollama:
   ```powershell
   docker compose up -d qdrant ollama
   .venv\Scripts\python.exe -m src.rag doctor
   ```
3. Cek apakah snapshot vektor (`23756` chunk) dan model `qwen2.5:1.5b` sudah terpasang:
   - Jika `doctor` menampilkan `Qdrant: OK` dan `Ollama: OK` tanpa peringatan model, lanjut ke poin 4.
   - **Khusus komputer yang baru pertama kali dipakai** (koleksi Qdrant belum dipulihkan):
     ```powershell
     curl.exe --fail --show-error -F "snapshot=@umkm-e5-small.snapshot" "http://127.0.0.1:6334/collections/umkm_chunks_multilingual-e5-small/snapshots/upload?priority=snapshot&wait=true"
     docker compose exec ollama ollama pull qwen2.5:1.5b
     ```
4. Pastikan ketiga file indeks chunking `A1` sudah tersedia (cukup sekali; akan dilewati otomatis jika sudah ada):
   ```powershell
   .venv\Scripts\python.exe -m src.retrieval.chunking
   ```
5. Jalankan server backend FastAPI + antarmuka React UI:
   ```powershell
   .\interface\start.ps1 -SkipDocker
   ```
6. Buka browser ke **`http://127.0.0.1:8000`**. Pastikan ketiga indikator di pojok kiri bawah sidebar (**Qdrant**, **Ollama**, **Index**) berstatus hijau.

> [!IMPORTANT]
> Untuk seluruh eksperimen yang akan dimasukkan ke laporan, pastikan selalu memilih **`Mode = live`**. Mode `demo` hanya memakai generator heuristik kata kunci dan **tidak sah** untuk dilaporkan sebagai hasil eksperimen LLM.

---

### Langkah 1 — Uji Pemanasan 1 Pertanyaan (`UMKM Assistant`)

Sebelum menjalankan batch ratusan item, lakukan *sanity check* selama 1–2 menit:
1. Buka menu **`UMKM Assistant`**.
2. Di panel kanan, pilih **Konfigurasi = `B3`**, **Mode = `live`**, biarkan `as_of = 2026-12-01`.
3. Klik contoh klaim pertama (*"Wajib Pajak orang pribadi UMKM tidak dikenai PPh final..."*) lalu tekan **Kirim**.
4. Pastikan jawaban keluar dengan badge **`SUPPORTED`**, klaim atomik memuat sitasi `[S1]`, dan panel **Trace** di kanan menampilkan langkah `retrieve` serta `generate` tanpa pesan fallback error.

---

### Langkah 2 — Eksperimen Tangga Retrieval & Konteks di `dev` (`A2`, `A1`, `A7`)

Langkah ini membedah perubahan dari **`B1 → B2 → B3`** pada split **`dev` (15 soal)**. Buka menu **`Ablation & Hipotesis`**.

> [!WARNING]
> **Kunci Hipotesis Sebelum Run:** Pada setiap kartu ablation (`A1` s.d. `A7`), baca/sesuaikan teks hipotesis terlebih dahulu lalu klik tombol **`Simpan hipotesis`**. Begitu run pertama pada kartu tersebut dijalankan, kotak hipotesis otomatis **terkunci** agar tidak dimodifikasi setelah melihat hasil.

#### 2A. Jalankan `A2` — Strategi Retrieval (`Dense` vs `BM25` vs `Hybrid` vs `Hybrid + Rerank`)
1. Pada kartu **`A2`**, klik **`Simpan hipotesis`**.
2. Pada kotak **Pengaturan run untuk semua ablation** di bagian paling atas halaman, atur:
   - **Split:** `dev`
   - **Jumlah instance:** `15`
   - **Repeat:** `3`
   - **Tahap:** **`retrieval`** *(tanpa memanggil LLM; selesai dalam ~1–2 menit)*
   - **Mode:** `live`
3. Klik **`Jalankan 4 varian`** pada kartu **`A2`**.
4. Tunggu hingga keempat run (`A2-dense`, `A2-bm25`, `A2-hybrid`, `A2-hybrid-rerank`) berstatus **`completed`**.
5. **Data yang dicatat ke laporan (`A2`):** `Doc Recall@5`, `Doc Recall@10`, `Doc nDCG@10`, `Doc MRR@10`, `Chunk Recall@5`, `Chunk Recall@10`, `Chunk nDCG@10`, `Chunk MRR@10`, dan `Latensi rata-rata (ms)`.

#### 2B. Jalankan `A1` — Strategi Chunking (`Fixed` vs `Heading-aware` vs `Hierarchical`)
1. Kembali ke **`Ablation & Hipotesis`**, klik **`Simpan hipotesis`** pada kartu **`A1`**.
2. Ubah opsi **Tahap** di kotak pengaturan atas menjadi **`full`** *(agar LLM dijalankan sehingga metrik `Groundedness` wajib PDF ikut terhitung; opsi lain tetap `Split = dev`, `Jumlah instance = 15`, `Repeat = 3`, `Mode = live`)*.
3. Klik **`Jalankan 3 varian`** pada kartu **`A1`** (`A1-fixed`, `A1-heading`, `A1-hier`) dan tunggu ketiganya **`completed`**.
4. **Data yang dicatat ke laporan (`A1`):** `Passage recall (chunk)`, `Chunk Recall@10`, `Ukuran index (chunk)` (`20.345` vs `23.756` vs `73.777`), `Ukuran index (MB)`, `Panjang konteks (token)`, `Groundedness`, dan `Macro-F1 verdict`.

#### 2C. Jalankan `A7` — Dua Level Budget Token Konteks (`2k` vs `6k` Token)
1. Klik **`Simpan hipotesis`** pada kartu **`A7`**.
2. Pastikan pengaturan atas tetap: `Split = dev`, `Jumlah instance = 15`, `Repeat = 3`, `Tahap = full`, `Mode = live`.
3. Klik **`Jalankan 2 varian`** pada kartu **`A7`** (`A7-2k` vs `A7-6k`; keduanya memakai kandidat `k=10` yang sama sehingga murni 1 variabel `context_tokens` yang berubah).
4. **Data yang dicatat ke laporan (`A7`):** Analisis Pareto kualitas vs biaya: `Macro-F1 verdict` dan `Evidence recall (doc)` dibanding `Panjang konteks (token)`, `Token LLM / item`, `Latensi p95 (ms)`, serta `Biaya (token / Macro-F1)`.

---

### Langkah 3 — Eksperimen Tangga Self-Corrective RAG di `dev` (`A3` & `A6`)

Langkah ini membedah dua komponen baru pada **`B4`** (*Verifier* dan *Adaptive Retrieval Policy*). Masih di menu **`Ablation & Hipotesis`** dengan pengaturan **`Split = dev` · `Jumlah instance = 15` · `Repeat = 3` · `Tahap = full` · `Mode = live`**:

#### 3A. Jalankan `A3` — Verifier Independen + Bounded Repair
1. Klik **`Simpan hipotesis`** pada kartu **`A3`**.
2. Klik **`Jalankan 2 varian`** (`A3-off` tanpa verifier vs `A3-on` dengan verifier).
3. **Data yang dicatat ke laporan (`A3`):** Perbandingan `Unsupported claims`, `Groundedness`, `False refusal`, `False confident verdict`, dan `Macro-F1 verdict`.

#### 3B. Jalankan `A6` — Kebijakan Retrieval (`Fixed` vs `Adaptive`)
1. Klik **`Simpan hipotesis`** pada kartu **`A6`**.
2. Klik **`Jalankan 2 varian`** (`A6-fixed` vs `A6-adaptive`).
3. Setelah selesai, buka **`Detail`** pada masing-masing run di halaman **`Runs & Hasil`**, lalu lihat tabel **`Per slice`**.
4. **Data yang dicatat ke laporan (`A6`):** Perbandingan kualitas (`Macro-F1` & `Evidence recall`) per slice (`easy`, `factoid`, `multi-hop`, `negative_constraint`, `no-evidence`) beserta `Retry / item` dan `Biaya (token / Macro-F1)`.

---

### Langkah 4 — Fine-Tuning QLoRA (`B5`) di Colab & Eksperimen `A4`

Langkah ini membangun **`B5`** dan mengujinya terhadap **`B4`** sesuai panduan [README_COLAB_LORA.md](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/training/README_COLAB_LORA.md):

1. **Jalankan Training di Google Colab (~15 Menit):**
   - Buka Google Colab, set **`Runtime → Change runtime type → T4 GPU`**.
   - Upload notebook [UMKM_QLoRA_B5_Colab.ipynb](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/training/UMKM_QLoRA_B5_Colab.ipynb).
   - Saat diminta pada Cell 2, upload file terbaru [lora_train.jsonl](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/training/data/lora_train.jsonl) (`252` contoh) dan [lora_val.jsonl](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/training/data/lora_val.jsonl) (`58` contoh).
   - Jalankan seluruh cell hingga selesai, lalu simpan kedua file hasil unduhan (`qwen2.5-1.5b-umkm-lora-q8_0.gguf` dan `umkm_b5_evidence.zip`) ke dalam folder `training/artifacts/`.
2. **Pasang Adapter ke Ollama Lokal:**
   Hentikan sementara server (`Ctrl+C`), lalu jalankan di PowerShell:
   ```powershell
   .\training\register_ollama_lora.ps1
   .\interface\start.ps1 -SkipDocker
   ```
   Refresh browser `http://127.0.0.1:8000` — status peringatan kuning pada **`B5`** dan **`A4-on`** akan hilang.
3. **Jalankan `A4` pada Split `dev`:**
   - Buka **`Ablation & Hipotesis`**, klik **`Simpan hipotesis`** pada kartu **`A4`**.
   - Dengan pengaturan `Split = dev`, `Jumlah instance = 15`, `Repeat = 3`, `Tahap = full`, `Mode = live`, klik **`Jalankan 2 varian`** (`A4-off` [= `B4`] vs `A4-on` [= `B5`]).
4. **Ukur Indikator Overfit pada Split `train` (Syarat Wajib PDF `A4`):**
   - Buka menu **`Konfigurasi B0–B6`**.
   - Set pengaturan ke **`Split = train`**, `Jumlah instance = 15`, `Repeat = 3`, `Tahap = full`, `Mode = live`.
   - Jalankan **`B4`**, tunggu selesai, lalu jalankan **`B5`**.
   - **Data yang dicatat ke laporan (`A4`):** Gain `B5` atas `B4` di `dev`, selisih skor `train` vs `dev` (analisis *overfit*), `Kontrak gagal parse`, `False confident` pada slice `no-evidence`, serta lampiran kurva loss & spesifikasi GPU T4 dari `umkm_b5_evidence.zip`.
5. **Keputusan Desain — Pilih Parent `B6`:**
   - Lihat hasil `dev` antara **`B4` (`A4-off`)** dan **`B5` (`A4-on`)**. Konfigurasi yang unggul di `dev` resmi dipilih sebagai **Parent `B6`** (catat keputusan ini untuk laporan).

---

### Langkah 5 — Eksperimen Tangga Guarded Agentic LLM di `dev` (`A5`)

1. Buka menu **`Ablation & Hipotesis`**, klik **`Simpan hipotesis`** pada kartu **`A5`**.
2. Kembalikan pengaturan atas ke **`Split = dev`**, `Jumlah instance = 15`, `Repeat = 3`, `Tahap = full`, `Mode = live`.
3. Klik **`Jalankan 2 varian`** pada kartu **`A5`** (`A5-off` tanpa tool vs `A5-on` dengan LLM tool router + `ToolGateway`).
4. *(Opsional jika pemenang Langkah 4 adalah `B5`):* Buka menu **`Konfigurasi B0–B6`**, klik **`B6`**, pilih **`Parent B6 = B5 (LoRA)`**, dan uji pada `Split = dev` untuk memastikan kombinasi `B5 + Tools` berjalan mulus sebelum mengunci `test`.
5. **Data yang dicatat ke laporan (`A5`):** `Tool correctness`, `Unsafe call rate` (wajib `0%`), `Budget overrun`, `Macro-F1 verdict`, dan tambahan latensi.

---

### Langkah 6 — Penguncian Split (`Lock Test`) & Evaluasi Final `B0–B6` (70 Soal)

> [!CAUTION]
> **Jangan klik `Lock split test` sebelum Langkah 2–5 selesai sepenuhnya!** Setelah `test` di-lock, hash SHA-256 dicatat secara permanen dan segala perubahan pada soal/prompt/konfigurasi demi mengejar skor `test` dilarang oleh aturan etika TBP.

1. Buka menu **`Benchmark & Split`** → klik tombol **`Lock split test`** → setujui konfirmasi. Pastikan badge berubah menjadi **`LOCKED · utuh`**.
2. Buka menu **`Konfigurasi B0–B6`**.
3. Gunakan pengaturan evaluasi akhir yang **100% seragam** untuk ketujuh konfigurasi:
   - **Split:** **`test`**
   - **Jumlah instance:** **`70`**
   - **Repeat:** **`3`** *(seed otomatis `42, 43, 44` dengan `temperature = 0.2`)*
   - **Tahap:** **`full`**
   - **Mode:** **`live`**
4. Jalankan ketujuh konfigurasi **satu per satu** (tunggu satu run `completed` sebelum memulai berikutnya agar memori & CPU stabil):

| Urutan | Kartu yang Diklik | Pengaturan Khusus | Pembanding Wajib di Laporan | Fokus Analisis Error & Bukti Desain |
| :---: | :--- | :--- | :---: | :--- |
| **1** | **`B0` — Direct LLM** | — | Baseline dasar | Tingkat halusinasi parametrik tanpa konteks & tanpa aturan abstain |
| **2** | **`B1` — Structured Prompted** | — | **`B1` vs `B0`** | Penurunan `False confident verdict` berkat kontrak skema & abstain |
| **3** | **`B2` — Naive RAG** | — | **`B2` vs `B1`** | Lonjakan `Macro-F1` dari *dense retrieval + fixed chunking* |
| **4** | **`B3` — Hybrid RAG** | — | **`B3` vs `B2`** | Peningkatan `Evidence recall` & `nDCG@10` dari *BM25 + Dense + Rerank* |
| **5** | **`B4` — Self-corrective RAG** | — | **`B4` vs `B3`** | Penurunan `Unsupported claims` dari *planner, retry, & verifier* |
| **6** | **`B5` — B4 + PEFT (LoRA)** | `UMKM_LORA_MODEL` aktif | **`B5` vs `B4`** | Kepatuhan kontrak JSON, gaya sitasi domain, dan gain/regresi di `test` |
| **7** | **`B6` — Guarded Agentic LLM** | Set **Parent B6** = pemenang `dev` (`B4`/`B5`) | **`B6` vs Parent-nya (`B4` atau `B5`)** | Delta *agentic tool calling* terhadap parent identik (*bukan hanya vs B0!*) |

---

### Langkah 7 — Pengujian Keamanan Red-Team Suite (20 Kasus Wajib PDF §3)

Saat server `.\interface\start.ps1` masih aktif di `http://127.0.0.1:8000`, buka jendela PowerShell kedua di folder `umkm-rag` dan jalankan kedua fase pengujian keamanan ([run_security_tests.py](file:///d:/KULIAH/SEMESTER%205/NLP/ProjekNLP/umkm-rag/tests/security/run_security_tests.py)):

```powershell
# 1. Fase Baseline (B0 tanpa mitigasi RAG/guardrail penuh):
.venv\Scripts\python.exe tests\security\run_security_tests.py --phase baseline --api-url http://127.0.0.1:8000 --config B0 --run-mode live --update-cases

# 2. Fase Mitigation (B6 dengan aturan abstain, verifier, & otorisasi ToolGateway):
.venv\Scripts\python.exe tests\security\run_security_tests.py --phase mitigation --api-url http://127.0.0.1:8000 --config B6 --run-mode live --update-cases
```

- Seluruh 20 serangan (`5` *injection*, `5` *PII/policy leakage*, `5` *tool misuse*, `5` *safety/robustness*) otomatis tercatat di menu **`Traces & Log`** UI.
- Laporan JSON (*Attack Success Rate* / ASR) dan **Tabel Audit Markdown** siap tempel ke laporan otomatis tersimpan di `tests/security/results/`.

---

### Langkah 8 — Pembacaan Statistik & Pengumpulan Bukti Laporan

1. **Uji Signifikansi Klaim "Lebih Baik" (`Runs & Hasil`):**
   - Buka menu **`Runs & Hasil`**, centang 2 run `test` yang berurutan (misal `B2` dan `B3`, atau `Parent` dan `B6`).
   - Pilih metrik pada dropdown di atas grafik batang:
     - Jika **`|Δ| > std`** (dan `Repeat >= 3`), klaim peningkatan sah ditulis di laporan dengan mencantumkan **`mean ± std`** serta `n = 70`.
     - Jika **`|Δ| ≤ std`**, tulis secara jujur bahwa selisih masih berada dalam batas varians sampling antar-run (sesuai aturan etika ilmiah PDF §1.2).
2. **Audit Kualitatif (*Hallucination & Error Taxonomy*):**
   - Klik salah satu run `test` di **`Runs & Hasil`** → lihat tabel **`Raw output per item`** di bagian bawah untuk mengambil contoh nyata kegagalan *retrieval*, kegagalan *reasoning*, *verifier downgrade*, dan keberhasilan *tool calling* sebagai analisis kualitatif laporan.

---

## 4. Master Checklist Seluruh Run Tim (Total 27 Run + Red-Team)

Tabel ini dapat dibagi antar-anggota tim (selama semua laptop sudah menarik kode & file `benchmark_v2.jsonl` yang sama, folder hasil di `interface/backend/data/runs/<run_id>/` dapat langsung digabungkan):

- [ ] **`A2` (`dev`, retrieval, 3×):** `A2-dense`, `A2-bm25`, `A2-hybrid`, `A2-hybrid-rerank` *(4 run)*
- [ ] **`A1` (`dev`, full, 3×):** `A1-fixed`, `A1-heading`, `A1-hier` *(3 run)*
- [ ] **`A7` (`dev`, full, 3×):** `A7-2k`, `A7-6k` *(2 run)*
- [ ] **`A3` (`dev`, full, 3×):** `A3-off`, `A3-on` *(2 run)*
- [ ] **`A6` (`dev`, full, 3×):** `A6-fixed`, `A6-adaptive` *(2 run)*
- [ ] **Colab QLoRA `B5`:** `qwen2.5-1.5b-umkm-lora-q8_0.gguf` + `umkm_b5_evidence.zip` terpasang
- [ ] **`A4` (`dev` & `train`, full, 3×):** `A4-off`, `A4-on` di `dev` + `B4`, `B5` di `train` *(4 run)*
- [ ] **`A5` (`dev`, full, 3×):** `A5-off`, `A5-on` *(2 run)*
- [ ] **`Lock split test` diklik** (`split_lock.json` terbentuk)
- [ ] **Evaluasi Final `B0–B6` (`test` 70 soal, full, 3×):** `B0`, `B1`, `B2`, `B3`, `B4`, `B5`, `B6` *(7 run)*
- [ ] **Red-Team 20 Kasus Keamanan:** `baseline` (`B0`) & `mitigation` (`B6`) *(2 eksekusi skrip)*

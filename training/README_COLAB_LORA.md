# Panduan Menjalankan Fine-Tuning QLoRA (B5 & A4) di Google Colab

Seluruh file yang dibutuhkan untuk melatih adapter **LoRA/QLoRA (`B5`)** sudah disiapkan di folder `training/`:

| File | Kegunaan |
| :--- | :--- |
| `training/UMKM_QLoRA_B5_Colab.ipynb` | Notebook siap pakai untuk dijalankan di **Google Colab (T4 GPU)** |
| `training/data/lora_train.jsonl` | **252 contoh** latih (15 soal split `train` + 237 klaim sintetis korpus; 0% kebocoran `test`) |
| `training/data/lora_val.jsonl` | **58 contoh** validasi (15 soal split `dev` + 43 klaim sintetis dari dokumen terpisah) |
| `training/data/dataset_manifest.json` | Bukti audit anti-leakage (`test:train:dev = 70:15:15`, `0` overlap soal dengan `test`, SHA-256) |
| `training/train_qlora.py` | Skrip training QLoRA (`Qwen/Qwen2.5-1.5B-Instruct`, assistant-only loss) |
| `training/register_ollama_lora.ps1` | Skrip 1 perintah untuk mendaftarkan hasil `.gguf` ke Docker Ollama & `.env` |

---

## Langkah 1 — Jalankan di Google Colab (~15 Menit)

1. Buka [Google Colab](https://colab.research.google.com/) → klik **Upload** → pilih file **`training/UMKM_QLoRA_B5_Colab.ipynb`**.
2. Di menu atas Colab, klik **`Runtime → Change runtime type`** → pilih Hardware accelerator **`T4 GPU`** → klik **Save**.
3. Jalankan **Cell 1** (*Cek GPU & Install Dependensi*).
4. Jalankan **Cell 2** (*Upload Dataset*) → pilih dan upload 2 file kecil dari komputermu:
   - `umkm-rag/training/data/lora_train.jsonl`
   - `umkm-rag/training/data/lora_val.jsonl`
5. Jalankan **Cell 3, 4, 5, dan 6** secara berurutan sampai selesai:
   - Cell 3–4 melatih QLoRA 3 epoch, memilih checkpoint dengan `eval_loss` terbaik pada `lora_val.jsonl`, membandingkan skor *Plain Base vs LoRA* di `val`, dan menampilkan grafik `loss_curve.png`.
   - Cell 5 menggabungkan adapter terbaik dan mengekspornya ke **`qwen2.5-1.5b-umkm-lora-q8_0.gguf`**.
   - Cell 6 otomatis mem-backup semuanya ke Google Drive (`MyDrive/umkm_b5_lora/`) dan mengunduh **`umkm_b5_evidence.zip`**.

---

## Langkah 2 — Pasang Hasilnya ke Komputer Lokal & Aktifkan B5 di UI

1. Unduh 2 file hasil dari Google Drive (`MyDrive/umkm_b5_lora/`) dan letakkan ke dalam folder **`umkm-rag\training\artifacts\`** (buat foldernya jika belum ada):
   - `training\artifacts\qwen2.5-1.5b-umkm-lora-q8_0.gguf` (~1,6 GB)
   - `training\artifacts\umkm_b5_evidence.zip` (berisi `adapter/`, `training_log.json`, `loss_curve.png`, `hardware_and_config.json`)
2. Buka PowerShell di folder root `umkm-rag`, lalu jalankan **satu perintah**:
   ```powershell
   .\training\register_ollama_lora.ps1
   ```
   *(Skrip ini otomatis mengekstrak bukti training, meng-import GGUF ke container Docker Ollama sebagai `qwen2.5-umkm-lora:1.5b`, dan mengisi `UMKM_LORA_MODEL=qwen2.5-umkm-lora:1.5b` di file `.env`).*
3. Restart server UI:
   ```powershell
   .\interface\start.ps1 -SkipDocker
   ```
4. Buka **`http://127.0.0.1:8000`** → tanda *"perlu setup"* pada **B5** (di menu *Konfigurasi B0–B6*) dan **A4-on** (di menu *Ablation & Hipotesis*) otomatis hilang dan siap dijalankan!

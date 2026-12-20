# UMKM Lab — Antarmuka Eksperimen B0–B6 & A1–A7

Folder ini berisi backend **FastAPI** (`backend/`) dan frontend **React + TypeScript** (`frontend/`) untuk menguji konfigurasi pembanding `B0–B6`, menulis dan mengunci hipotesis `A1–A7`, menjalankan evaluasi `dev` / `locked test` dengan repeatability `>= 3`, serta memeriksa *trace* per request.

## 1. Prasyarat

- **Python >= 3.12** dan **`uv`**
- **Node.js >= 18** dan **`npm`**
- **Docker Desktop** (untuk Qdrant dan Ollama pada mode `live`)

## 2. Setup Awal (Sekali per Komputer)

Dari folder root `umkm-rag`:

```powershell
.\interface\setup.ps1
```

Lalu nyalakan Qdrant & Ollama dan unduh model generator (`qwen2.5:1.5b`):

```powershell
docker compose up -d qdrant ollama
docker compose exec ollama ollama pull qwen2.5:1.5b
.venv\Scripts\python.exe -m src.rag doctor
```

Jika koleksi Qdrant belum dibangun untuk korpus terbaru:

```powershell
.venv\Scripts\python.exe -m src.rag build --rebuild
```

## 3. Menjalankan Aplikasi

```powershell
.\interface\start.ps1
```

Buka **`http://127.0.0.1:8000`**.  
*(Jika mengembangkan UI dengan hot-reload: jalankan backend di port `8000`, lalu jalankan `npm run dev` di `interface/frontend/` dan buka `http://127.0.0.1:5173`).*

## 4. Kesiapan Konfigurasi (B0–B6 & A1–A7)

| Konfigurasi / Ablation | Status | Catatan |
| :--- | :--- | :--- |
| **B0, B1, B2, B3, B4, B6** | Siap langsung (`live` / `demo`) | Menggunakan `qwen2.5:1.5b` + `multilingual-e5-small` + `rank_bm25` |
| **A2, A3, A5, A6, A7** | Siap langsung | Variabel retrieval, verifier, tools, adaptive policy, dan token budget |
| **B5 & A4-on (LoRA/QLoRA)** | Perlu adapter | Isi `UMKM_LORA_MODEL` di `.env` dengan nama model Ollama ber-adapter |
| **A1-heading & A1-hier** | Perlu index varian | Memerlukan koleksi Qdrant terpisah untuk strategi chunking non-fixed |

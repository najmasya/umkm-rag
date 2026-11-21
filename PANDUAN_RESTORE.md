# Memulihkan dan Menjalankan UMKM RAG

Panduan ini untuk Windows PowerShell. Snapshot sudah berisi vektor dan isi dari 23.756 potongan dokumen. **Jangan jalankan `build` atau `build --rebuild` jika ingin memakai hasil embedding yang sudah dibagikan.**

## 1. Siapkan proyek

Pastikan Docker Desktop sedang berjalan dan `uv` sudah terpasang. Buka PowerShell di folder proyek yang berisi `docker-compose.yml`, `pyproject.toml`, dan `uv.lock`.

Pastikan tiga file berikut tersedia di jalur yang tepat, relatif terhadap folder proyek:

| File | Lokasi |
| --- | --- |
| Snapshot Qdrant (sekitar 137 MB) | `umkm-e5-small.snapshot` |
| Manifest indeks | `outputs/umkm_chunks_multilingual-e5-small_manifest.json` |
| Korpus asli | `extracted/jsonl/corpus_chunks.jsonl` |

Gunakan manifest dan korpus dari versi yang sama dengan snapshot. Jangan edit atau format ulang korpus karena kode memeriksa SHA-256 dari isi file, termasuk akhir baris.

```powershell
uv sync --locked
```

Proyek membutuhkan Python 3.12 atau lebih baru. `uv` menyiapkan environment proyek; GPU tidak wajib.

## 2. Pulihkan snapshot ke Qdrant

Verifikasi file yang diterima:

```powershell
(Get-FileHash -Algorithm SHA256 -LiteralPath 'umkm-e5-small.snapshot').Hash
```

Untuk snapshot yang dibagikan, hasilnya harus `46B7A9C64B30979C4A7837C819E2A276C4AD26EC3BDB0FEDD3E5F9767E76C8F9` (huruf besar atau kecil tidak masalah).

Jalankan Qdrant dengan versi yang ditetapkan di Compose (`v1.14.1`). Periksa bahwa endpoint lokal siap dan lihat daftar koleksinya:

```powershell
docker compose up -d qdrant
$qdrant = 'http://127.0.0.1:6334'
(Invoke-RestMethod -Uri "$qdrant/collections").result.collections
```

Jika koneksi ditolak segera setelah container dinyalakan, tunggu beberapa detik lalu ulangi pengecekan. Jika daftar sudah berisi `umkm_chunks_multilingual-e5-small` dan datanya perlu dipertahankan, berhenti dulu dan cadangkan koleksi tersebut. Pemulihan di bawah mengutamakan isi snapshot atas data yang sudah ada.

```powershell
$collection = "$qdrant/collections/umkm_chunks_multilingual-e5-small"
curl.exe --fail --show-error -F 'snapshot=@umkm-e5-small.snapshot' "$collection/snapshots/upload?priority=snapshot&wait=true"
```

Setelah respons upload menunjukkan `"status":"ok"`, periksa jumlah potongan yang dipulihkan:

```powershell
(Invoke-RestMethod -Uri $collection).result.points_count
```

Hasil yang diharapkan: `23756`. Jika jumlahnya berbeda, periksa respons upload dan `docker compose logs qdrant` sebelum lanjut. Snapshot hanya perlu dipulihkan sekali selama volume `qdrant_data` masih ada. Jangan gunakan `docker compose down -v` jika ingin mempertahankan hasil pemulihan.

## 3. Uji retrieval tanpa Ollama

```powershell
uv run python -m src.rag ask "Berapa upah minimum Provinsi Sumatera Barat tahun 2025?" --k 5
```

Perintah ini menampilkan hingga lima potongan dokumen, ID, dan skor; hasilnya juga ditulis ke `outputs/last_query.json`. Program tetap memakai `intfloat/multilingual-e5-small` untuk mengubah pertanyaan menjadi vektor, tetapi tidak menghitung ulang vektor dokumen. Pemakaian pertama bisa memerlukan internet untuk mengunduh model embedding. Jika muncul pesan manifest tidak ditemukan atau korpus berubah, periksa kembali jalur dan versi kedua file di langkah 1.

## 4. Jalankan Streamlit (opsional)

Untuk chat yang menghasilkan jawaban, jalankan Ollama dan unduh modelnya. Biarkan Qdrant tetap aktif.

```powershell
docker compose up -d ollama
docker compose exec ollama ollama pull qwen2.5:1.5b
uv run python -m src.rag doctor
uv run python -m streamlit run app.py --server.address 127.0.0.1
```

Buka <http://127.0.0.1:8501>. Streamlit memakai Qdrant di port host `6334` dan Ollama di port host `11435` sesuai `src/config.json`. Pada jawaban pertama, tokenizer generator mungkin perlu diunduh. Untuk pemakaian berikutnya, cukup nyalakan layanan yang dibutuhkan dan jalankan kembali perintah retrieval atau Streamlit; tidak perlu upload snapshot lagi.

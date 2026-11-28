# Ruang Regulasi UMKM

Antarmuka Streamlit untuk tanya jawab regulasi UMKM dengan kutipan dari korpus dokumen lokal.

Jika sudah menerima snapshot Qdrant, ikuti [panduan pemulihan dan menjalankan proyek](PANDUAN_RESTORE.md) agar tidak perlu membuat indeks ulang.

## Menjalankan di komputer host

Dari direktori proyek, siapkan dependensi, Qdrant, dan Ollama:

```powershell
uv sync --locked
docker compose up -d qdrant ollama
docker compose exec ollama ollama pull qwen2.5:1.5b
uv run python -m src.rag doctor
```

Buat indeks hanya jika belum memakai snapshot yang dibagikan:

```powershell
uv run python -m src.rag build
```

Gunakan `uv run python -m src.rag build --rebuild` jika korpus berubah atau koleksi sudah ada tetapi manifest indeks hilang. Unduhan awal model embedding dan tokenizer memerlukan internet. **Jangan rebuild jika ingin mempertahankan snapshot yang sudah dipulihkan.**

Kemudian jalankan antarmuka:

```powershell
uv run python -m streamlit run app.py --server.address 127.0.0.1
```

Buka `http://127.0.0.1:8501`. Streamlit membaca `src/config.json` dan memakai port host `11435` untuk Ollama serta `6334` untuk Qdrant. Riwayat chat disimpan selama sesi; setiap pertanyaan diproses secara independen.

## Mode retrieval dan filter

Tiga mode tersedia melalui CLI maupun sidebar Streamlit:

- `dense`: pencarian semantik di Qdrant dengan embedding `intfloat/multilingual-e5-small`.
- `keyword`: BM25 (`rank_bm25`) atas judul, heading, dan isi chunk; berguna untuk istilah seperti `NIB`, `KBLI`, `SPP-IRT`, atau `BPJPH`.
- `hybrid`: fusi dense dan keyword dengan reciprocal rank fusion; ini mode default di `src/config.json`.

Filter dapat dikombinasikan:

| Opsi | Arti |
| --- | --- |
| `--topic` | Topik persis seperti payload chunk, misalnya `Ketenagakerjaan`. |
| `--status-hukum` | `BERLAKU`, `BERLAKU_DIUBAH`, atau `TERHIMPUN`. |
| `--domain` | `pajak`, `legalitas`, `ketenagakerjaan`, `pembiayaan`, `bpom`, `ekspor`, `halal`, `administrasi`, atau `pangan`. |
| `--instansi` | Bagian nama instansi penerbit, dicocokkan tanpa membedakan huruf besar/kecil. |
| `--tahun` | Tahun terbit dokumen, format `YYYY`. |

Filter domain, instansi, dan tahun diterjemahkan menjadi daftar `doc_id`; topik dan status memakai payload index Qdrant. Jika tidak ada dokumen yang cocok, retrieval mengembalikan hasil kosong tanpa memanggil model generasi.

Contoh:

```powershell
uv run python -m src.rag ask "Berapa upah minimum Provinsi Sumatera Barat tahun 2025?" --mode hybrid --k 5
uv run python -m src.rag ask "SPP-IRT NIB KBLI" --mode keyword --k 3
uv run python -m src.rag ask "UMP Sumatera Barat" --domain ketenagakerjaan --tahun 2025 --mode keyword
uv run python -m src.rag ask "Syarat NIB" --domain legalitas --instansi BKPM --mode hybrid
```

Tambahkan `--generate` untuk meminta jawaban dari Ollama. Prompt ada di `prompts/generator_v1.md`; jawaban hanya diterima jika memuat sitasi `[S1]` yang valid. Jika konteks tidak cukup atau sitasi tidak valid, sistem mengembalikan `Informasi tidak ditemukan dalam dokumen yang dirujuk.`

## Pengujian

```powershell
uv run python -m unittest discover -s tests -v
```

Tes mencakup pemetaan domain, filter metadata, BM25, fusi hybrid, pemuatan prompt, validasi sitasi, generate dengan HTTP tiruan, dan alur Streamlit.

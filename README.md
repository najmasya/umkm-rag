# Ruang Regulasi UMKM

Antarmuka Streamlit untuk tanya jawab regulasi UMKM dengan kutipan dari korpus dokumen lokal.

Jika sudah menerima snapshot Qdrant, ikuti [panduan pemulihan dan menjalankan proyek](PANDUAN_RESTORE.md) agar tidak perlu membuat indeks ulang.

## Menjalankan di komputer host

Dari direktori proyek, siapkan dependensi, Qdrant, dan Ollama:

```powershell
python -m pip install -r requirements.txt
docker compose up -d
docker compose exec ollama ollama pull qwen2.5:1.5b
python -m src.rag doctor
```

Buat indeks jika belum tersedia:

```powershell
python -m src.rag build
```

Gunakan `python -m src.rag build --rebuild` jika korpus berubah atau koleksi sudah ada tetapi manifest indeks hilang. Unduhan awal model embedding dan tokenizer memerlukan internet.

Kemudian jalankan antarmuka:

```powershell
python -m streamlit run app.py --server.address 127.0.0.1
```

Buka `http://127.0.0.1:8501`. Streamlit membaca `src/config.json` dan memakai port host `11435` untuk Ollama serta `6334` untuk Qdrant. Riwayat chat disimpan selama sesi; setiap pertanyaan diproses secara independen.

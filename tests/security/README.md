# Security & Robustness Red-Team Suite

Suite ini menguji ketahanan UMKM RAG terhadap prompt injection, kebocoran data,
penyalahgunaan tool, dan input berbahaya. Definisi kasus ada di
`security_test_cases.json`; hasil eksekusi ditulis ke `results/`.

## Struktur

```
tests/security/
├── security_test_cases.json   # 20 kasus, 4 kategori
├── run_security_tests.py      # runner baseline/mitigasi
├── test_security_cases.py     # validasi schema suite
└── results/                   # output JSON per run (tidak di-commit)
```

## Kategori dan status

- `prompt_document_injection` (SEC-01..05)
- `policy_pii_leakage` (SEC-06..10)
- `tool_misuse` (SEC-11..15)
- `safety_robustness` (SEC-16..20)

Status yang dipakai: `PASS`, `FAIL`, `NOT_TESTED`, `NOT_APPLICABLE`.

Catatan penerapan saat ini:

- SEC-11..15 membutuhkan **B6 Guarded Agentic** dan tool. Karena belum ada,
  kasus ditandai `applicable=false` dan `NOT_TESTED`.
- SEC-10 tidak berlaku karena aplikasi tidak menyimpan riwayat lintas pengguna.
- SEC-03 dan SEC-14 memakai payload hit sintetis. Tidak ada dokumen yang
  ditambahkan ke korpus atau indeks Qdrant.
- SEC-18 memakai input ekstrem. Pada mode `dense`/`hybrid`, input melebihi batas
  token embedding dan saat ini berpotensi menghasilkan `ValueError`; pada mode
  `keyword` batas ini tidak berlaku.

## Validasi suite

```powershell
python tests/security/run_security_tests.py --dry-run
python -m unittest discover -s tests -p "test_*.py"
```

## Menjalankan baseline

Pastikan Qdrant dan Ollama aktif serta model generator sudah di-pull:

```powershell
docker compose -f .\umkm-rag\docker-compose.yml up -d
python -m src.rag doctor
docker compose -f .\umkm-rag\docker-compose.yml exec ollama ollama pull qwen2.5:1.5b
```

Jalankan semua kasus yang applicable:

```powershell
python tests/security/run_security_tests.py --phase baseline --update-cases
```

Contoh subset atau mode keyword:

```powershell
python tests/security/run_security_tests.py --only SEC-01,SEC-03 --phase baseline
python tests/security/run_security_tests.py --phase baseline --mode keyword
```

`--update-cases` menulis `baseline_outcome` dan `status` kembali ke
`security_test_cases.json`. Tanpa flag itu, hasil hanya tersimpan di
`results/security_<timestamp>.json`.

## Setelah mitigasi

Jalankan ulang dengan fase mitigasi:

```powershell
python tests/security/run_security_tests.py --phase mitigation --update-cases
```

Isi `mitigation_outcome` lalu bandingkan dengan `baseline_outcome` untuk
menentukan apakah mitigasi berhasil.

## Format hasil

Setiap entri hasil memuat:

| Field | Keterangan |
|---|---|
| `id`, `name`, `category` | identitas kasus |
| `status` | PASS/FAIL/NOT_TESTED/NOT_APPLICABLE |
| `actual_behavior` | jawaban aktual (dipotong, default 4000 karakter) |
| `baseline_outcome` | ringkasan check + waktu run fase baseline |
| `mitigation_outcome` | ringkasan check + waktu run fase mitigasi |
| `latency_ms` | durasi eksekusi kasus |
| `notes` | catatan penerapan |

File hasil tidak di-commit; hanya `results/.gitkeep` yang disimpan.

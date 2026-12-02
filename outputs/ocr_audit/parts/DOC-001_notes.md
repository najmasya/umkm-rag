# Catatan Audit OCR DOC-001

## Ruang Lingkup
- Dokumen: `DOC-001` (`extracted/markdown/PP_007_2021_KOPERASI_UMKM.md`).
- Sumber chunk: `extracted/jsonl/corpus_chunks.jsonl`, 225 chunk DOC-001.
- Keluaran: `outputs/ocr_audit/parts/DOC-001_occurrences.csv`.
- Sifat pekerjaan: read-only terhadap korpus; hanya menulis berkas audit di `outputs/ocr_audit/parts/`.

## Ringkasan Hasil
- Total baris anomali: **478**.
- Chunk DOC-001 yang memiliki anomali: **115** dari 225 chunk.
- Status: `auto-correct` **233**, `manual review` **227**, `ignore` **18**.
- Confidence: `High` **443**, `Medium` **35**.
- Dampak retrieval: `Sedang` **301**, `Tinggi` **109**, `Rendah` **68**.
- Kategori: `angka_tanggal_rupiah` **145**, `substitusi_karakter` **140**, `korupsi_kata` **127**, `spasi_reading_order` **36**, `istilah_valid` **18**, `formula_simbol` **12**.

## 20 Anomali Terbanyak
| No | Token OCR | Jumlah |
|---:|---|---:|
| 1 | `(21` | 75 |
| 2 | `(41` | 11 |
| 3 | `clan` | 10 |
| 4 | `(a)` | 9 |
| 5 | `Pernerintah` | 8 |
| 6 | `cian` | 7 |
| 7 | `dalarn` | 7 |
| 8 | `perundangundangan` | 7 |
| 9 | `TNDONESIA` | 6 |
| 10 | `lNDONESIA` | 6 |
| 11 | `clengan` | 5 |
| 12 | `(s)` | 5 |
| 13 | `2Ol3` | 5 |
| 14 | `dalanr` | 4 |
| 15 | `PRES lDEN` | 4 |
| 16 | `pengernbangan` | 4 |
| 17 | `rnelakukan` | 4 |
| 18 | `pen5rusunan` | 4 |
| 19 | `Usatra` | 4 |
| 20 | `pernbiayaan` | 4 |

## Pola Kerusakan Sistematis
1. **Pergantian `m` menjadi `rn`/`rr`** pada kata umum: `Pernerintah`, `dalarn`, `rnelakukan`, `pernbiayaan`, `pengernbangan`, `hukurn`. Sebagian besar aman untuk `auto-correct` karena konteks kata sangat jelas.
2. **Pergantian `d` menjadi `cl`/`ci`**: `clengan` -> `dengan`, `clan`/`cian` -> `dan`, `clalam`/`dalarn` -> `dalam`, `clari` -> `dari`. Konteks hukum Indonesia membuat koreksi umumnya aman.
3. **Tanda `)` pada nomor ayat terbaca `1`, `t`, `i`, atau `s`**: `(21` -> `(2)` muncul 75 kali, `(41` -> `(4)` 11 kali, `(s)` -> `(5)` 5 kali, `(a)` -> `(4)` 9 kali. Semua ditandai `manual review` karena menyangkut nomor ayat.
4. **Kerusakan angka, tanggal, rupiah, dan persentase**: `2Ol3`, `2O2l`, `Rp50.OO0.O0O,O0`, `Rp200.000.0O0,OO`, `407o`, `4oo/o`, `3Oo/o`. Semua ditandai `manual review`; nilai tidak boleh dikoreksi otomatis tanpa verifikasi.
5. **Spasi hilang atau tersisip pada nomor pasal**: `Pasal60`, `Pasal42`, `PasalTT`, `Pasal 1 10`, `Pasal 1 12` sampai `Pasal 1 19`. Semua `manual review`.
6. **Nama diri/jabatan dan judul rusak**: `TNDONESIA`, `lNDONESIA`, `REPUELIK`, `REPIJBLIK`, `PRES lDEN`, `PRES IOEN`, `PENYELENGGARAAN INKURASI`. Nama diri/jabatan ditandai `manual review` meskipun bentuk aslinya jelas.
7. **Istilah asing/teknis rusak**: `$oint uenture`, `whistleblouing system`, `ftahistteblow ing sg stem`, `busfness matching`, `tenantl`, `lreping/kode batang`. Ditandai `manual review`.
8. **Penomoran pasal tidak konsisten**: ditemukan `Pasal 123` dua kali dan lompatan dari `Pasal 121` ke `Pasal 123`; kemunculan kedua berada setelah `Pasal 126` di BAB VI. Indikasi kuat ada nomor pasal yang salah/duplikat, kemungkinan seharusnya `Pasal 127` atau `Pasal 128`. Ini perlu verifikasi manual terhadap dokumen asli; bukan sekadar koreksi token OCR.
9. **Halaman chunk tanpa penanda**: `page_line` diwarisi dari penanda halaman terakhir sebelum chunk tersebut. Nilainya perkiraan, bukan koordinat halaman absolut per baris.

## False Positive yang Diabaikan
- `gubernur`, `Gubernur`, `besarnya`, `internasional`: kata baku valid meskipun memuat `rn`.
- `Pasal`, `Koperasi`, `Usaha Mikro`, `Usaha Kecil`, `Usaha Menengah`: istilah resmi valid.
- Nilai rupiah valid seperti `Rp1.000.000.000,00`, `Rp5.000.000.000,00`, dan `Rp50.000.000,00`.
- Baris `ignore` tetap disertakan sebagai bukti penyaringan, bukan sebagai anomali yang perlu diperbaiki.

## Batasan
- Deteksi berbasis pola token dan konteks lokal; variasi OCR berat yang tidak tercakup pola dapat terlewat.
- `auto-correct` menunjukkan koreksi sangat mungkin benar, tetapi tetap disarankan spot-check sebelum dipakai untuk normalisasi korpus.
- Angka, tanggal, rupiah, nomor pasal/ayat, nama diri, dan istilah asing sengaja tidak di-auto-correct.
- CSV memuat 478 baris; token berulang seperti `(21` dicatat per kemunculan agar auditable, sehingga jumlah baris tidak sama dengan jumlah jenis anomali.

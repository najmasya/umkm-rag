# Catatan Audit OCR DOC-211

## Ruang Lingkup
- Dokumen: `DOC-211` (`extracted/markdown/pp_51_2023_perubahan_pp_36_2021.md`, 1.338 baris, 27 halaman).
- Sumber chunk: `extracted/jsonl/corpus_chunks.jsonl`, 32 chunk DOC-211.
- Sifat pekerjaan: read-only terhadap korpus; hanya menulis artefak audit.

## Ringkasan Hasil
- Total baris anomali: **241** (satu duplikat persis dihapus saat konsolidasi).
- Chunk dengan anomali: **28 dari 32**.
- Status: `auto-correct` **46**, `manual review` **130**, `ignore` **65**.
- Confidence: `High` **196**, `Medium` **44**, `Low` **1**.
- Dampak retrieval: `Tinggi` **86**, `Sedang` **40**, `Rendah` **115**.
- Kategori: `substitusi_karakter` **101**, `angka_tanggal_rupiah` **39**, `spasi_reading_order` **39**, `formula_simbol` **37**, `korupsi_kata` **16**, `istilah_valid` **7**, `lainnya` **2**.

## 20 Anomali Terbanyak

| No | Anomali | Jumlah |
|---:|---|---:|
| 1 | `(21` | 27 |
| 2 | `o` | 8 |
| 3 | `(41` | 6 |
| 4 | `2O2l` | 4 |
| 5 | `PRES!DEN` | 4 |
| 6 | `beium` | 3 |
| 7 | `Pasal 3O` | 3 |
| 8 | `noi` | 2 |
| 9 | `(71` | 2 |
| 10 | `Pasal 268` | 2 |
| 11 | `(2t` | 2 |
| 12 | `REPUBLIK TNDONESIA` | 2 |
| 13 | `2l November` | 2 |
| 14 | `dimalsud` | 2 |
| 15 | `Pasal 3 1` | 2 |
| 16 | `Pasal 318` | 2 |
| 17 | `UMPttt` | 2 |
| 18 | `pen1rusunan` | 2 |
| 19 | `Ayat (l)` | 2 |
| 20 | `REPTIBLIK TNDONESIA` | 1 |

## Pola Kerusakan Sistematis
1. **Tutup kurung `)` terbaca `1`/`t`** pada nomor ayat: `(21` -> `(2)`, `(41` -> `(4)`, `(2t` -> `(2)`. Semua manual review karena menyangkut nomor rujukan.
2. **Sufiks huruf pasal terbaca angka**: `Pasal 268` -> `Pasal 26B`, `Pasal 318` -> `Pasal 31B`, `Pasal 348`/`34E}` -> `Pasal 34B`. Dampak tinggi, manual review.
3. **Formula upah rusak**: `UMKlnzl`, `UMK1rsy`, `UMK6*ry`, `UM6*t`, `UMPttt`. Simbol `o` yang berdiri sendiri kemungkinan `α`, bukan huruf `o`.
4. **Angka/tanggal/rupiah**: `2O2l`, `2OO3`, `2l November`, `Rp2.95O.936`. Manual review.
5. **Reading-order/layout**: blok Pasal 30 teracak; nomor halaman menempel ke teks (`-8b.`, `-t215.`, `-13Upah`); penomoran paragraf terpisah dari isi.
6. **Korupsi kata**: `daiam` -> `dalam`, `beium` -> `belum`, `dimalsud` -> `dimaksud`, `tenlang` -> `tentang`, `kualifrkasi` -> `kualifikasi`.

## False Positive / Ignore
- `SK No 187388A` dan kode footer SK: valid.
- `Pasal 26A`, `Pasal 81A`, `Pasal 81B`, `Pasal 81C`: sufiks pasal valid.
- `ttd`: singkatan sah.
- `Rp2.950.935,56`: nilai rupiah valid.
- `1-TPT Kab/Kota`: notasi sah, berbeda dari `I-TPT`.
- `NOMOR 6899`: nomor Tambahan Lembaran Negara valid.
- `PRES!DEN` dan varian kop surat: error OCR nyata, tetapi dampak retrieval rendah; dicatat sebagai `ignore`.

## Catatan Retrieval
- Jangan auto-normalisasi formula, nomor pasal, tanggal, atau rupiah.
- Prioritas manual: formula Pasal 26/26A/32, sufiks pasal 26B/31B/34B, dan tenggat November/Januari.
- Blok Pasal 30 perlu verifikasi ke PDF asli sebelum dipakai.

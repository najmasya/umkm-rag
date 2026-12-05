# Catatan Audit OCR DOC-011

- Total baris anomali: **630**
- Chunk DOC-011 dengan anomali: **97** dari 164
- Status: {'auto-correct': 171, 'ignore': 10, 'manual review': 449}
- Confidence: {'High': 586, 'Medium': 38, 'Low': 6}
- Dampak retrieval: {'Tinggi': 58, 'Rendah': 89, 'Sedang': 483}
- Kategori: {'substitusi_karakter': 88, 'korupsi_kata': 106, 'istilah_valid': 10, 'angka_tanggal_rupiah': 378, 'spasi_reading_order': 40, 'formula_simbol': 7, 'lainnya': 1}

## 20 Anomali Terbanyak

| No | Anomali | Jumlah |
|---:|---|---:|
| 1 | `(21` | 63 |
| 2 | `(U` | 27 |
| 3 | `{21` | 10 |
| 4 | `2O2L` | 9 |
| 5 | `l2l` | 7 |
| 6 | `2O2l` | 6 |
| 7 | `4Oo/o` | 6 |
| 8 | `2O2t` | 5 |
| 9 | `2Ol8` | 5 |
| 10 | `4,99o/o` | 5 |
| 11 | `(71` | 4 |
| 12 | `2OO9` | 4 |
| 13 | `(l)` | 3 |
| 14 | `(41` | 3 |
| 15 | `25o/o` | 3 |
| 16 | `(s)` | 3 |
| 17 | `temtang` | 3 |
| 18 | `O,5o/o` | 3 |
| 19 | `22o/o` | 3 |
| 20 | `3%o` | 3 |

## Catatan

- Banyak error persentase/rupiah/tahun bersifat manual review.
- `Wqiib`, `brrto`, `linal`, `dimalisud`, `repubuk` adalah error kata kunci yang berdampak retrieval.
- Nama institusi pada kop surat sering rusak tetapi dampaknya rendah.
- `linalool`/`linalyl` adalah istilah valid dan tidak boleh dikoreksi.

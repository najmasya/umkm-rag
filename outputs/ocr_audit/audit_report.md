# Audit OCR DOC-001, DOC-011, dan DOC-211

Dokumen ini adalah hasil audit ekstraksi/OCR. **Tidak ada perubahan pada korpus, kode, atau indeks Qdrant.** Koreksi belum diterapkan.

## Ringkasan

- Total kemunculan anomali: **1349**
- Total baris inventaris (anomali + koreksi + kategori): **842**
- Total rekomendasi koreksi terpilih: **451**
- Chunk dengan anomali: **240** dari 421 chunk di tiga dokumen
- Status: `auto-correct` **450**, `manual review` **806**, `ignore` **93**.
- Confidence: `High` **1225**, `Medium` **117**, `Low` **7**.
- Dampak retrieval: `Tinggi` **253**, `Sedang` **824**, `Rendah` **272**.
- Frekuensi dihitung dalam tiga dokumen audit ini, bukan seluruh korpus.
- Status `campuran` berarti satu anomali memiliki keputusan berbeda antar dokumen.

## Metode

1. Markdown dan seluruh chunk ketiga dokumen dibaca berurutan.
2. Pemindaian pola OCR dilakukan untuk karakter dan kata yang mencurigakan.
3. Setiap kandidat diverifikasi terhadap konteks kalimat dan `chunk_id`.
4. Anomali diklasifikasikan, diberi confidence, dampak retrieval, dan status.
5. Rekomendasi koreksi hanya memuat auto-correct high-confidence dan manual review berdampak tinggi.

## Cakupan per Dokumen

| Dokumen | Kemunculan | Chunk dengan anomali | Auto-correct | Manual review | Ignore |
|---|---:|---:|---:|---:|---:|
| DOC-001 | 478 | 115 | 233 | 227 | 18 |
| DOC-011 | 630 | 97 | 171 | 449 | 10 |
| DOC-211 | 241 | 28 | 46 | 130 | 65 |

## Distribusi Kategori

| Kategori | Jumlah |
|---|---:|
| angka_tanggal_rupiah | 562 |
| substitusi_karakter | 329 |
| korupsi_kata | 249 |
| spasi_reading_order | 115 |
| formula_simbol | 56 |
| istilah_valid | 35 |
| lainnya | 3 |

## 25 Anomali Terbanyak

| Anomali OCR | Jumlah |
|---|---:|
| `(21` | 165 |
| `(U` | 27 |
| `(41` | 20 |
| `2O2l` | 11 |
| `clan` | 10 |
| `{21` | 10 |
| `dalarn` | 9 |
| `(a)` | 9 |
| `2O2L` | 9 |
| `Pernerintah` | 8 |
| `perundangundangan` | 8 |
| `(s)` | 8 |
| `(71` | 8 |
| `o` | 8 |
| `cian` | 7 |
| `l2l` | 7 |
| `TNDONESIA` | 6 |
| `lNDONESIA` | 6 |
| `(l)` | 6 |
| `4Oo/o` | 6 |
| `clengan` | 5 |
| `(2t` | 5 |
| `pen5rusunan` | 5 |
| `2Ol3` | 5 |
| `2O2t` | 5 |

## Temuan Utama

### DOC-001

- 478 kemunculan pada 115/225 chunk.
- Korupsi berat: `m` menjadi `rn`/`rr` (`Pernerintah`, `dalarn`, `rnelakukan`), `d` menjadi `cl`/`ci` (`clan`, `cian`, `clengan`).
- Tanda tutup kurung pada nomor ayat sering terbaca `1`/`t`: `(21` -> `(2)`, `(41` -> `(4)`.
- Ada indikasi masalah penomoran pasal (duplikasi/urutan), bukan sekadar OCR; perlu verifikasi manual.
- Koreksi leksikal aman antara lain `clan` -> `dan`, `cian` -> `dan`, `dalarn` -> `dalam`, `Pernerintah` -> `Pemerintah`.

### DOC-011

- 630 kemunculan pada 97/164 chunk.
- Kata kunci pajak rusak: `Wqiib` -> `Wajib`, `kewqiiban` -> `kewajiban`, `brrto` -> `bruto`, `linal` -> `final`, `dimalisud` -> `dimaksud`, `repubuk` -> `republik`.
- Banyak angka/tahun/rupiah/persentase harus manual review: `2O2l`, `4Oo/o`, `Rpl.000.000...`.
- `Rpl` ambigu antara `Rp1` dan `Rp`; jangan auto-correct tanpa konteks.

### DOC-211

- 241 kemunculan pada 28/32 chunk.
- Error artikel: `Pasal 268` -> `Pasal 26B`, `Pasal 318` -> `Pasal 31B`, `Pasal 348`/`34E}` -> `Pasal 34B`.
- Formula upah rusak: `UMKlnzl`, `UMK1rsy`, `UM6*t`, `UMPttt`; simbol `o` kemungkinan `α`.
- Blok Pasal 30 mengalami reading-order berat; jangan rekonstruksi otomatis.

## Rekomendasi Koreksi Terpilih

Total **458** rekomendasi: **336** auto-correct dan **122** manual review.

| Keputusan | Jumlah |
|---|---:|
| auto-correct | 336 |
| manual review | 122 |

### Auto-correct Terbanyak

| Anomali OCR | Koreksi | Jumlah | Dokumen |
|---|---|---:|---|
| `clan` | `dan` | 10 | DOC-001 |
| `dalarn` | `dalam` | 9 | DOC-001 |
| `Pernerintah` | `Pemerintah` | 8 | DOC-001 |
| `perundangundangan` | `perundang-undangan` | 8 | DOC-001; DOC-011 |
| `cian` | `dan` | 7 | DOC-001 |
| `clengan` | `dengan` | 5 | DOC-001 |
| `pen5rusunan` | `penyusunan` | 5 | DOC-001 |
| `daiam` | `dalam` | 4 | DOC-001 |
| `dalanr` | `dalam` | 4 | DOC-001 |
| `pengernbangan` | `pengembangan` | 4 | DOC-001 |
| `Pasai` | `Pasal` | 4 | DOC-001 |
| `rnelakukan` | `melakukan` | 4 | DOC-001 |
| `Usatra` | `Usaha` | 4 | DOC-001 |
| `pernbiayaan` | `pembiayaan` | 4 | DOC-001 |
| `yarrg` | `yang` | 4 | DOC-001; DOC-011 |
| `lJsaha` | `Usaha` | 3 | DOC-001 |
| `clan/atau` | `dan/atau` | 3 | DOC-001 |
| `I(operasi` | `Koperasi` | 3 | DOC-001 |
| `men5rusun` | `menyusun` | 3 | DOC-001 |
| `pernerintahan` | `pemerintahan` | 3 | DOC-001 |

### Manual Review Berdampak Tinggi

| Anomali OCR | Dugaan koreksi | Jumlah | Contoh konteks |
|---|---|---:|---|
| `o` | `α (alfa)` | 8 | ayat (2) yang disimbolkan dengan o merupakan |
| `2Ol3` | `2013` | 5 | Mikro, Kecil, dan Menengah (Lembaran Negara Republik Indonesia Tahun 2Ol3 Nomor  |
| `2O2l` | `2021` | 5 | ara Republik Indonesia. Ditetapkan di Jakarta pada tanggal 2 Februari 2O2l PRESI |
| `2Ol4` | `2014` | 3 | tuk Usaha Mikro dan Kecil (Lembaran Negara Republik li-rdonesia Tahun 2Ol4 Nomor |
| `25o/o` | `25%` | 3 | 25o/o |
| `3%o` | `3%` | 3 | dapat memperoleh tarif sebesar 3%o (tiga persen) lebih |
| `Pasal 3O` | `Pasal 30` | 3 | dimaksud dalam Pasal 3O ayat (2) huruf a harus |
| `Pasal 1 1` | `Pasal 11` | 2 | . kerjasama antar-Koperasi; dan c. kemitraan dengan badan usaha lain, Pasal 1 1  |
| `Pasal 2 1` | `Pasal 21` | 2 | DEN REPUBLIK INDONESIA -t4- ### Bagian Keempat Pemberdayaan Koperasi Pasal 2 1 ( |
| `Pasal 9 1` | `Pasal 91` | 2 | S lOEN REPUBLIK INDONESIA -56- ### Bagian Keempat Pengembangan Usaha Pasal 9 1 ( |
| `Pasal l2O` | `Pasal 120` | 2 | ##### Pasal 121 (1) Berdasarkan lapor.an sebagaimana dimaksud dalam Pasal l2O, K |
| `3Oo/o` | `30%` | 2 | frastnrktur publik ya:rg telah beroperasi dan belum rnemenuhi alokasi 3Oo/o (tig |
| `22o/o` | `22%` | 2 | a. 22o/o {dua puluh dua persen) yang berlaku pada Tahun |
| `noi` | `nol` | 2 | nilai 0,1O (noi koma satu nol) sampai dengan |
| `Pasal 268` | `Pasal 26B` | 2 | yakni Pasal 26A dan Pasal 268 sehingga berbunyi sebagai |
| `2l November` | `21 November` | 2 | paling lambat tanggal 2l November tahun |
| `Pasal 3 1` | `Pasal 31` | 2 | Pasal 3 1 |
| `Pasal 318` | `Pasal 31B` | 2 | yakni Pasal 31A dan Pasal 318 sehingga berbunyi sebagai |
| `UMPttt` | `UMP(t)` | 2 | x UMPttt |
| `Ayat (l)` | `Ayat (1)` | 2 | Ayat (l) |

## False Positive / Ignore

Status `ignore` dipakai untuk istilah valid atau noise layout yang tidak layak dikoreksi. Contoh yang paling sering muncul:

| Token | Jumlah | Alasan umum |
|---|---:|---|
| `PRES!DEN` | 4 | Teks letterhead/kop hasil pindai; galat OCR nyata tetapi tidak memengaruhi isi pasal, sehingga diaba |
| `internasional` | 3 | Kata baku valid meski memuat 'rn'; bukan korupsi OCR. |
| `Pasal` | 2 | Kata baku valid; jangan dianggap 'Pasa1'. |
| `besarnya` | 2 | Kata baku valid meski memuat 'rn'; bukan korupsi OCR. |
| `gubernur` | 2 | Kata baku valid meski memuat 'rn'; bukan korupsi OCR. |
| `Gubernur` | 2 | Kata baku valid meski memuat 'rn'; bukan korupsi OCR. |
| `REPUBLIK TNDONESIA` | 2 | Teks letterhead/kop hasil pindai; galat OCR nyata tetapi tidak memengaruhi isi pasal, sehingga diaba |
| `Koperasi` | 1 | Istilah resmi valid. |
| `Usaha Mikro` | 1 | Istilah resmi valid. |
| `Usaha Kecil` | 1 | Istilah resmi valid. |
| `Usaha Menengah` | 1 | Istilah resmi valid. |
| `Rp1.000.000.000,00` | 1 | Nilai rupiah valid; bukan korupsi. |
| `Rp5.000.000.000,00` | 1 | Nilai rupiah valid; bukan korupsi. |
| `Usaha,` | 1 | Bentuk valid; koma hanya tanda baca. |
| `Rp50.000.000,00` | 1 | Nilai rupiah valid; bukan korupsi. |

## Risiko Retrieval

- **Tinggi**: istilah kunci, nomor pasal/ayat, tahun, persentase, rupiah, formula, dan nama institusi.
- **Sedang**: kata isi yang masih bisa dikenali dari konteks, tetapi mengganggu exact match/BM25.
- **Rendah**: kop surat, nomor halaman, dan noise layout.
- Dense retrieval tetap memakai teks rusak sampai korpus dibersihkan dan Qdrant di-rebuild; normalisasi query saja tidak cukup.

## Keterbatasan

- `page_line` adalah perkiraan dari penanda halaman/baris markdown, bukan koordinat PDF.
- Koreksi kata berat atau formula tetap membutuhkan PDF asli; direktori `corpus/` tidak tersedia di workspace.
- Beberapa anomali adalah masalah reading order, bukan substitusi karakter.
- Rekomendasi belum diterapkan; tabel ini adalah gate sebelum implementasi.

## Artefak

- `outputs/ocr_audit/anomaly_occurrences.csv` - semua kemunculan.
- `outputs/ocr_audit/anomaly_inventory.csv` - inventaris agregat.
- `outputs/ocr_audit/correction_recommendations.csv` - rekomendasi terpilih.
- `outputs/ocr_audit/parts/` - hasil audit per dokumen dan catatan.

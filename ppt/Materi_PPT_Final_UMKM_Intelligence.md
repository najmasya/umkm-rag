# Materi Presentasi Final Project — UMKM Intelligence

Panduan penyusunan 25 slide. Bagian **Isi slide** dapat langsung disalin ke PowerPoint; bagian **Cara menjelaskan** adalah catatan presentasi; bagian **Arahan visual** berisi petunjuk membuat grafik atau diagram, bukan teks yang harus ditampilkan.

Gunakan bahasa sederhana saat menyampaikan materi. Istilah teknis tetap dicantumkan seperlunya agar sesuai dengan laporan penelitian.

---

# A. Pendahuluan

## Slide 1 — Cover

### Isi slide

**UMKM Intelligence**

Sistem Verifikasi Regulasi UMKM Berbasis Retrieval-Augmented Generation (RAG) dan Agentic Verification

Nama anggota kelompok • NIM • Mata kuliah • Dosen pengampu • Universitas

**Arahan visual:** Gunakan ilustrasi pelaku UMKM, dokumen regulasi, dan pencarian informasi. Sesuaikan judul dengan judul resmi laporan.

## Slide 2 — Latar Belakang

### Isi slide

- Informasi regulasi UMKM tersebar di berbagai dokumen dan sumber.
- Pelaku usaha perlu menemukan aturan yang tepat, termasuk pasal dan status keberlakuannya.
- AI dapat menjawab pertanyaan dengan cepat, tetapi jawabannya belum tentu didukung oleh dokumen yang benar.
- Dibutuhkan sistem yang tidak hanya memberikan jawaban, tetapi juga membantu menemukan dan memeriksa sumbernya.

**Solusi:** UMKM Intelligence menggabungkan pencarian dokumen regulasi, model AI, dan pemeriksaan bukti.

**Cara menjelaskan:** Bayangkan pelaku usaha ingin mengetahui persyaratan sertifikasi atau perizinan. Daripada membaca banyak dokumen satu per satu, sistem membantu menemukan bagian yang relevan dan menunjukkan sumber yang digunakan.

**Arahan visual:** Diagram tiga masalah → satu solusi. Gunakan ikon dokumen, pencarian, dan verifikasi; hindari paragraf panjang.

## Slide 3 — Rumusan Masalah dan Tujuan

### Isi slide

| Rumusan masalah | Tujuan |
|---|---|
| Bagaimana menemukan informasi regulasi yang relevan? | Mengembangkan pencarian dokumen dan bagian regulasi yang tepat. |
| Bagaimana memastikan jawaban AI memiliki dasar bukti? | Menggabungkan pencarian, generasi jawaban, dan pemeriksaan klaim. |
| Komponen apa yang membantu meningkatkan kualitas sistem? | Membandingkan tujuh konfigurasi dan melakukan studi ablasi. |
| Seberapa andal dan efisien sistem yang dikembangkan? | Mengukur kualitas keputusan, keamanan, dan kebutuhan komputasi. |

**Arahan visual:** Dua kolom: pertanyaan penelitian dan tujuan. Rumusan di atas merupakan usulan berdasarkan eksperimen; sesuaikan dengan rumusan resmi pada BAB I.

## Slide 4 — Apa yang Dilakukan UMKM Intelligence?

### Isi slide

Sistem menerima pertanyaan atau klaim terkait regulasi UMKM, mencari sumber hukum yang relevan, lalu memberikan keputusan disertai bukti.

| Keputusan | Artinya |
|---|---|
| SUPPORTED | Bukti yang ditemukan mendukung klaim. |
| REFUTED | Bukti yang ditemukan bertentangan dengan klaim. |
| NOT_ENOUGH_EVIDENCE | Bukti yang ditemukan belum mencukupi. |

**Cara menjelaskan:** Sistem tidak harus selalu menjawab benar atau salah. Jika informasi yang diperlukan tidak ditemukan, sistem dapat menyatakan bahwa bukti belum cukup.

**Arahan visual:** Tampilkan tiga kartu keputusan dengan warna hijau, merah, dan kuning. Jika tersedia, masukkan tangkapan layar aplikasi asli beserta satu contoh keluaran dan sitasi.

---

# B. Data dan Metodologi

## Slide 5 — Basis Pengetahuan Regulasi

### Isi slide

| Indikator | Jumlah |
|---|---:|
| Dokumen regulasi dan kebijakan | 372 |
| Potongan teks (chunk) | 23.756 |
| Rata-rata panjang potongan | 230,8 kata |

Cakupan informasi: perizinan, perpajakan, ketenagakerjaan, sertifikasi halal, legalitas usaha, dan kebijakan UMKM lainnya.

Setiap dokumen dilengkapi identitas, jenis, domain, status, dan tanggal berlaku.

**Cara menjelaskan:** Dokumen hukum dapat sangat panjang. Karena itu, dokumen dibagi menjadi bagian yang lebih kecil agar sistem dapat mencari informasi spesifik tanpa harus membaca seluruh dokumen sekaligus.

**Arahan visual:** Tiga angka besar di bagian atas. Di bawahnya, tampilkan alur 372 dokumen → ekstraksi teks → 23.756 chunk. Jangan membuat grafik distribusi kategori karena jumlah dokumen per kategori belum tersedia.

## Slide 6 — Dataset dan Pembagian Pengujian

### Isi slide

| Karakteristik | Train | Development | Test | Total |
|---|---:|---:|---:|---:|
| Pertanyaan | 15 | 15 | 70 | 100 |
| Unanswerable | 2 | 2 | 8 | 12 |
| Out-of-corpus | 3 | 3 | 12 | 18 |

- Pembagian data dilakukan secara stratified (agar karakteristik pertanyaan terwakili), seed 20261125.
- Validasi: 15 pertanyaan × 3 pengulangan = 45 evaluasi per konfigurasi.
- Test: 70 pertanyaan × 3 pengulangan = 210 evaluasi per konfigurasi yang diuji.
- Seed evaluasi: 42, 43, 44.

**Cara menjelaskan:** Data development digunakan saat mencoba dan menentukan konfigurasi, sedangkan data test dipisahkan untuk menilai performa akhir terhadap pertanyaan yang tidak digunakan saat pengembangan.

**Arahan visual:** Buat stacked bar 15% train, 15% development, 70% test. Letakkan tabel kecil di bawah grafik. Kategori unanswerable dan out-of-corpus dapat beririsan, jadi jangan dijumlahkan sebagai satu kategori.

## Slide 7 — Alur Sistem dari Awal hingga Akhir

### Isi slide

**Tahap persiapan (offline):** kumpulkan dokumen → ekstraksi teks dan metadata → pembagian dokumen → pembentukan indeks pencarian. Model juga disesuaikan menggunakan QLoRA.

**Tahap penggunaan (online):** pertanyaan pengguna → pencarian bukti → pemeriksaan kecukupan informasi → generasi jawaban → verifikasi → keputusan dan sitasi.

```mermaid
flowchart TD
    subgraph OFF["Persiapan data dan model"]
        A[372 dokumen] --> B[Ekstraksi dan metadata]
        B --> C[Chunking]
        C --> D[Dense index]
        C --> E[BM25 index]
        F[Data pelatihan] --> G[Fine-tuning QLoRA]
    end
    subgraph ON["Pemrosesan pertanyaan"]
        H[Pertanyaan] --> I[Query planning]
        I --> J[Retrieval dan reranking]
        J --> K{Bukti cukup?}
        K -->|Belum, retry tersedia| I
        K -->|Cukup atau retry habis| L[Tool gateway]
        L --> M[Model bahasa]
        M --> N[Verifier dan repair]
        N --> O[Keputusan dan sitasi]
    end
    D --> J
    E --> J
    G --> M
```

**Arahan visual:** Gunakan dua warna untuk offline dan online. Beri label bahwa query planner, retry, verifier, dan tool gateway hanya aktif sesuai konfigurasi; diagram ini menggambarkan pipeline lengkap, bukan seluruh baseline.

## Slide 8 — Bagaimana Sistem Menemukan Bukti?

### Isi slide

- **Heading-aware chunking:** membagi dokumen dengan mengikuti judul dan struktur isinya.
- **Dense retrieval (multilingual-e5-small, 384 dimensi):** mencari teks berdasarkan kesamaan makna.
- **BM25:** mencari kecocokan istilah, nama, atau nomor regulasi secara langsung.
- **Hybrid retrieval:** menggabungkan kedua jenis pencarian.
- **Reranking:** mengurutkan kembali kandidat untuk menempatkan bukti yang lebih relevan di atas.
- **Filtering:** menyaring dokumen berdasarkan domain dan waktu keberlakuan.

**Cara menjelaskan:** Dense retrieval membantu menemukan istilah dengan makna serupa, sedangkan BM25 berguna ketika kata atau nomor regulasi harus ditemukan secara tepat. Keduanya saling melengkapi.

**Arahan visual:** Buat alur pertanyaan → dua jalur (dense/E5 dan BM25) → penggabungan hasil → reranking → penyaringan metadata → bukti untuk LLM. Tambahkan Qdrant sebagai basis data vektor. Untuk pembanding: fixed chunking 320 kata dengan overlap 50 kata.

## Slide 9 — Penyesuaian Model Bahasa (QLoRA)

### Isi slide

Tujuan: membantu model memahami cara membaca bukti, memberi keputusan, dan mengikuti format jawaban.

| Parameter | Nilai |
|---|---|
| Model | Qwen2.5-1.5B-Instruct |
| Contoh pelatihan | 252 |
| Contoh validasi | 58 |
| Metode | PEFT QLoRA |
| Kuantisasi pelatihan | 4-bit NF4 |
| Rank / Alpha / Dropout | 16 / 32 / 0,05 |
| Model akhir | GGUF q8_0, dijalankan melalui Ollama |

**Cara menjelaskan:** Alih-alih melatih ulang seluruh model, QLoRA menyesuaikan sebagian kecil parameter tambahan. Model belajar pola tugas verifikasi regulasi dengan kebutuhan pelatihan yang lebih ringan. Data test tidak digunakan.

**Arahan visual:** Model dasar (bobot dibekukan) + adapter (bagian yang dilatih) → gabungkan model → ekspor → Ollama. Letakkan parameter rinci sebagai tabel kecil; cukup jelaskan konsepnya secara lisan.

## Slide 10 — Tujuh Konfigurasi Eksperimen

### Isi slide

| Kode | Konfigurasi | Apa yang ditambahkan? |
|---|---|---|
| B0 | Direct LLM | AI menjawab langsung tanpa pencarian. |
| B1 | Structured Prompt | Aturan jawaban, format JSON, dan kebijakan abstain. |
| B2 | Naive RAG | Pencarian dense dan fixed chunking. |
| B3 | Hybrid RAG | BM25 + dense, heading-aware, reranking, filtering. |
| B4 | Adaptive RAG | Perencanaan pencarian, retry, dan verifier. |
| B5 | QLoRA | Model yang telah disesuaikan pada arsitektur B4. |
| B6 | Guarded Agentic RAG | Pemeriksaan tambahan melalui tool terotorisasi. |

B6 diuji dengan dasar B4 dan B5 pada validasi; B5 dipilih sebagai dasar B6 sebelum test.

**Arahan visual:** Buat tujuh kotak bertingkat dari B0 hingga B6. Tambahkan satu label fungsi pada tiap tahap. Jangan memberi kesan bahwa setiap perubahan pasti memperbaiki performa.

## Slide 11 — Bagaimana Sistem Dievaluasi?

### Isi slide

| Aspek | Metrik utama | Maknanya |
|---|---|---|
| Pencarian | Recall@10 | Berapa banyak bukti relevan yang ditemukan di 10 hasil teratas. |
| Urutan hasil | MRR@10, nDCG@10 | Apakah bukti yang relevan muncul di posisi awal. |
| Ketepatan keputusan | Accuracy, Macro-F1 | Apakah keputusan benar dan bagaimana kinerjanya untuk ketiga kategori. |
| Dasar jawaban | Groundedness, Citation Precision | Apakah klaim didukung bukti dan sumber yang dikutip relevan. |
| Keandalan | False Confident, False Refusal, Parse Failed | Apakah model terlalu yakin, terlalu sering menolak, atau gagal mengikuti format. |
| Efisiensi | Token, latensi | Berapa banyak informasi yang diproses dan waktu yang diperlukan. |

**Cara menjelaskan:** Tidak cukup mengukur jawaban benar. Sistem juga harus memakai bukti yang sesuai, tidak menebak ketika informasi kurang, dan tetap dapat menjawab ketika bukti cukup.

**Arahan visual:** Gunakan 4 kelompok ikon: retrieval, kualitas jawaban, keamanan/keandalan, efisiensi. Metrik lainnya seperti Recall@5, Evidence Recall, p95 latency, dan tool correctness dapat ditaruh di catatan, bukan dipaksakan ke layar.

---

# C. Evaluasi Baseline

Gunakan pola slide yang konsisten: **perubahan konfigurasi → tabel validasi dan test → grafik perbandingan → satu kesimpulan**. Nilai persentase dibulatkan dari hasil laporan.

## Slide 12 — B0 dan B1: Apakah Instruksi Saja Cukup?

### Isi slide

| Metrik | B0 Validasi | B1 Validasi | B1 Test |
|---|---:|---:|---:|
| Accuracy | 71,11% | 33,33% | 34,76% |
| Macro-F1 | 0,4242 | 0,2232 | 0,2390 |
| Groundedness | 0% | 0% | 0% |
| False Confident | 44,44% | 44,44% | 16,67% |
| False Refusal | 25,00% | 72,22% | 74,14% |
| Parse Failed | 0% | 0% | 0,48% |

**Analisis:** B0 memiliki akurasi tinggi pada validasi, tetapi jawabannya tidak menggunakan dokumen regulasi sebagai bukti. B1 lebih konsisten mengikuti format JSON, namun terlalu sering menolak pertanyaan karena tidak memiliki sumber informasi eksternal.

**Pesan utama:** Instruksi yang baik saja belum cukup untuk membuat jawaban regulasi dapat dipercaya.

**Arahan grafik:** Grouped bar chart, kelompok Accuracy, Groundedness, False Refusal; seri B0 validasi, B1 validasi, B1 test. Sumbu 0–100%. B0 test belum tersedia secara valid; jangan menggambarnya sebagai nol.

## Slide 13 — B2: Apa yang Berubah Saat AI Diberi Dokumen?

### Isi slide

B2 menambahkan dense retrieval dan fixed chunking.

| Metrik | Validasi | Test |
|---|---:|---:|
| Document Recall@10 | 0,6528 | 0,6480 |
| Chunk Recall@10 | 0,2500 | 0,1894 |
| Accuracy | 46,67% | 31,43% |
| Macro-F1 | 0,3181 | 0,2150 |
| Groundedness | 51,43% | 38,51% |
| False Confident | 0% | 27,78% |
| Latensi | 259,5 s | 227,6 s |

**Analisis:** Model mulai menggunakan bukti dari dokumen, tetapi belum selalu menemukan bagian yang tepat. Pada test, groundedness meningkat dibanding B1, sementara akurasi justru menurun dari 34,76% menjadi 31,43%.

**Pesan utama:** Memberi dokumen kepada AI belum cukup; bagian dokumen yang diberikan juga harus relevan.

**Arahan grafik:** Bandingkan B1 dan B2 pada test: Accuracy (34,76% vs 31,43%), Groundedness (0% vs 38,51%), False Confident (16,67% vs 27,78%). Gunakan grouped bar 0–100%.

## Slide 14 — B3: Mencari Bukti dengan Lebih Tepat

### Isi slide

B3 menggabungkan pencarian kata kunci dan makna, mempertahankan struktur dokumen, mengurutkan kembali hasil, dan menyaring regulasi.

| Metrik | Validasi | Test |
|---|---:|---:|
| Document Recall@10 | 0,6667 | 0,5790 |
| Chunk Recall@10 | 0,3484 | 0,2539 |
| Chunk MRR@10 | 0,3483 | 0,2281 |
| Accuracy | 44,44% | 36,19% |
| Groundedness | 62,62% | 60,34% |
| Citation Precision | 53,61% | 54,74% |
| Latensi | 188,3 s | 141,2 s |

**Analisis:** Dibanding B2 pada test, pencarian bagian regulasi meningkat 34,05% secara relatif (0,1894 → 0,2539). Groundedness meningkat 21,83 poin persentase dan citation precision naik 32,17 poin persentase. Cakupan dokumen pada test justru turun, sehingga tidak semua metrik meningkat.

**Pesan utama:** Sistem lebih baik menemukan bagian regulasi yang dapat digunakan untuk membangun jawaban dan sitasi.

**Arahan grafik:** Grouped bar B2 vs B3 test:
- Chunk Recall@10: 0,1894 vs 0,2539
- Chunk MRR@10: 0,1257 vs 0,2281
- Groundedness: 0,3851 vs 0,6034
- Citation Precision: 0,2257 vs 0,5474

Gunakan sumbu 0–1, tampilkan tiga angka kenaikan utama sebagai KPI. Perubahan ini merupakan hasil kombinasi komponen B3; kontribusi masing-masing diuji pada ablasi.

## Slide 15 — B4: Memeriksa Kecukupan Bukti Sebelum Menjawab

### Isi slide

B4 merencanakan pencarian, memeriksa kecukupan bukti, mencari ulang maksimal dua kali, lalu memeriksa hasil jawaban.

| Metrik | Validasi | Test |
|---|---:|---:|
| Accuracy | 42,22% | 37,14% |
| Macro-F1 | 0,2910 | 0,2532 |
| Groundedness | 67,86% | 59,50% |
| False Confident | 0% | 19,44% |
| False Refusal | 72,22% | 70,11% |
| Latensi | 147,3 s | 136,8 s |

**Analisis:** Pada test, keputusan tanpa bukti memadai berkurang dibanding B3 (30,56% → 19,44%). Akan tetapi, 70,11% pertanyaan yang seharusnya dapat dijawab justru ditolak.

**Pesan utama:** Sistem lebih berhati-hati, tetapi harus tetap mampu menjawab ketika bukti sudah cukup.

**Arahan grafik:** Grouped bar B3 vs B4 test: Accuracy 36,19% vs 37,14%; False Confident 30,56% vs 19,44%; False Refusal 69,54% vs 70,11%. Tambahkan alur kecil: cari → periksa → cari ulang jika perlu → verifikasi.

## Slide 16 — B5: Apakah Penyesuaian Model Membantu?

### Isi slide

B5 menggantikan model dasar B4 dengan model hasil fine-tuning QLoRA.

| Metrik | Validasi | Test |
|---|---:|---:|
| Accuracy | 60,00% | 65,71% |
| Macro-F1 | 0,4017 | 0,5424 |
| Groundedness | 100% | 82,78% |
| False Confident | 0% | 19,44% |
| False Refusal | 50,00% | 35,63% |
| Parse Failed | 0% | 13,10% |
| Latensi | 117,9 s | 589,3 s |

**Analisis:** Pada test, akurasi meningkat 28,57 poin persentase dari B4 dan Macro-F1 meningkat dari 0,2532 menjadi 0,5424. Model juga lebih jarang menolak pertanyaan yang dapat dijawab. Namun, standar deviasi accuracy 0,24 dan Macro-F1 0,32, kegagalan format, serta waktu pemrosesan tinggi menunjukkan bahwa hasil belum stabil.

**Pesan utama:** Fine-tuning memberi peningkatan rata-rata terbesar, tetapi stabilitas dan efisiensi model masih menjadi tantangan.

**Arahan grafik:** Before-after B4 vs B5 test: Accuracy 37,14% vs 65,71%; Macro-F1 0,2532 vs 0,5424; Groundedness 59,50% vs 82,78%; False Refusal 70,11% vs 35,63%. Jika memakai satu sumbu persentase, konversi Macro-F1 menjadi 25,32% vs 54,24%. Tambahkan error bar untuk accuracy dan Macro-F1 jika memungkinkan.

## Slide 17 — B6: Pemeriksaan Tambahan Melalui Tool

### Isi slide

Sistem dapat menjalankan empat alat bantu resmi internal: pencarian korpus, pemeriksaan versi dokumen, pemeriksaan tanggal berlaku, dan pemeriksaan checklist label. Penggunaan dibatasi enam kali, bersifat read-only, dan mengikuti otorisasi.

| Metrik | Validasi | Test |
|---|---:|---:|
| Accuracy | 62,22% | 21,43% |
| Macro-F1 | 0,4150 | 0,1335 |
| Groundedness | 84,13% | 78,95% |
| Citation Precision | 34,52% | 55,56% |
| False Confident | 0% | 11,11% |
| False Refusal | 47,22% | 91,95% |
| Token | 5.789 | 5.401 |
| Latensi | 160,7 s | 207,2 s |

**Analisis:** B6 berbasis B5 unggul dalam accuracy dan Macro-F1 di antara konfigurasi RAG pada validasi, tetapi pada test terlalu sering menolak pertanyaan yang dapat dijawab. Ketepatan sitasi meningkat dan false confident menurun dibanding B5, tetapi akurasi turun tajam.

**Pesan utama:** Lebih banyak pemeriksaan tidak selalu berarti hasil lebih baik. Sistem harus mengenali kapan alat bantu diperlukan.

**Arahan grafik:** Grouped bar B5 vs B6 test: Accuracy 65,71% vs 21,43%; Citation Precision 24,21% vs 55,56%; False Confident 19,44% vs 11,11%; False Refusal 35,63% vs 91,95%. Soroti 91,95% sebagai temuan utama.

## Slide 18 — Perbandingan Seluruh Konfigurasi

### Isi slide

| Konfigurasi | Accuracy Val | Accuracy Test | Macro-F1 Val | Macro-F1 Test |
|---|---:|---:|---:|---:|
| B0 | 71,11% | N/A | 0,4242 | N/A |
| B1 | 33,33% | 34,76% | 0,2232 | 0,2390 |
| B2 | 46,67% | 31,43% | 0,3181 | 0,2150 |
| B3 | 44,44% | 36,19% | 0,2866 | 0,2444 |
| B4 | 42,22% | 37,14% | 0,2910 | 0,2532 |
| B5 | 60,00% | **65,71%** | 0,4017 | **0,5424** |
| B6 (B5) | 62,22% | 21,43% | 0,4150 | 0,1335 |

- B5: rata-rata accuracy, Macro-F1, dan groundedness terbaik pada test yang tersedia.
- B6: citation precision tertinggi serta false confident terendah, namun false refusal sangat tinggi.
- B0 belum memiliki hasil test yang valid; perbandingan lengkap masih memerlukan pengujian ulang.

**Arahan grafik:** Dua grouped bar chart berdampingan: Accuracy validation vs test dan Macro-F1 validation vs test. B0 test dianggap N/A, bukan nol. Soroti B5 dan B6; tambahkan error bar jika tersedia.

---

# D. Studi Ablasi

Studi ablasi menguji perubahan komponen secara lebih terpisah pada development set. Tujuannya untuk memahami komponen mana yang berkontribusi terhadap performa, bukan untuk mengukur hasil test akhir.

## Slide 19 — A1 dan A2: Cara Membagi dan Mencari Dokumen

### Isi slide

**A1 – Chunking**

| Metrik | Fixed | Heading-aware | Hierarchical |
|---|---:|---:|---:|
| Chunk Recall@10 | 0,3119 | **0,3484** | 0,2984 |
| Chunk MRR@10 | 0,0987 | 0,3483 | **0,3833** |
| Groundedness | 0,1528 | **0,5317** | 0,4583 |
| Indeks | 115,09 MB | **85,89 MB** | 231,19 MB |
| Latensi | 325,8 s | **120,9 s** | 496,9 s |

**A2 – Retrieval**

| Metrik | Dense | BM25 | Hybrid | Hybrid + Rerank |
|---|---:|---:|---:|---:|
| Doc Recall@10 | 0,5556 | 0,6667 | 0,6250 | 0,6667 |
| Chunk Recall@10 | 0,3700 | 0,3359 | **0,3934** | 0,3484 |
| Macro-F1 | 0,1614 | 0,2339 | 0,2400 | **0,2590** |
| Citation Precision | 0,1111 | 0,3540 | 0,4778 | **0,5889** |
| Latensi | 138,2 s | 120,4 s | 112,3 s | **111,7 s** |

**Analisis:** Heading-aware memberikan keseimbangan terbaik antara kualitas pencarian, penyimpanan, dan waktu. Hybrid + reranking menghasilkan kualitas sitasi dan keputusan yang lebih baik, walaupun hybrid tanpa reranking memiliki Chunk Recall@10 lebih tinggi.

**Arahan grafik:** Dua panel: A1 grouped bar Chunk Recall@10 dan Groundedness; A2 grouped bar Macro-F1 dan Citation Precision. Tampilkan ukuran indeks dan latensi sebagai angka kecil. Jika ruang terbatas, pindahkan tabel lengkap ke appendix.

## Slide 20 — A3 dan A4: Pemeriksa Jawaban vs Penyesuaian Model

### Isi slide

| Metrik | Tanpa verifier | Dengan verifier | Tanpa QLoRA | Dengan QLoRA |
|---|---:|---:|---:|---:|
| Accuracy | 42,22% | 31,11% | 42,22% | **60,00%** |
| Macro-F1 | 0,2865 | 0,2026 | 0,2910 | **0,4017** |
| Groundedness | 41,67% | 39,29% | 67,86% | **100%** |
| False Refusal | 69,44% | 83,33% | 72,22% | **50,00%** |
| Parse Failed | 2,22% | 44,44% | 6,67% | **0%** |

**Analisis:** Verifier belum meningkatkan kualitas keputusan dan justru meningkatkan kegagalan format. Sebaliknya, QLoRA memberikan peningkatan akurasi 17,78 poin persentase pada studi ablasi serta menurunkan penolakan.

**Arahan grafik:** Dua panel before-after. A3 bandingkan accuracy dan false refusal; A4 bandingkan accuracy dan groundedness. Tampilkan penurunan/kenaikan dengan panah, bukan klaim signifikansi statistik.

## Slide 21 — A5, A6 dan A7: Kualitas vs Waktu Pemrosesan

### Isi slide

**A5 – Tool calling (hanya retrieval):**
- Token: 209 → 1.313.
- Latensi: 9,6 → 53,6 detik.

**A6 – Kebijakan pencarian:**

| Metrik | Fixed | Adaptive |
|---|---:|---:|
| Accuracy | 48,89% | 42,22% |
| Groundedness | 64,29% | 67,86% |
| Latensi | 252,2 s | 125,2 s |

**A7 – Batas konteks:**

| Metrik | 2.000 token | 6.000 token |
|---|---:|---:|
| Accuracy | 37,78% | 53,33% |
| Macro-F1 | 0,2577 | 0,3500 |
| False Confident | 0% | 22,22% |
| Total token | 3.201 | 7.820 |
| Latensi | 111,8 s | 263,9 s |

**Analisis:** Tool dan konteks tambahan membutuhkan sumber daya lebih banyak. Konteks yang lebih panjang membantu beberapa metrik, tetapi juga meningkatkan keputusan tanpa dukungan bukti yang cukup. Adaptive retrieval lebih cepat pada ablasi ini, meski akurasi lebih rendah.

**Arahan visual:** Tiga kolom A5, A6, A7. Soroti angka 6,28× token pada A5, penurunan latensi 50,36% pada A6, dan kenaikan latensi 2,36× pada A7. Pisahkan token dan latensi karena satuannya berbeda.

---

# E. Studi Kasus dan Keamanan

## Slide 22 — Mengapa Sistem Berhasil atau Gagal?

### Isi slide

| Kasus | Pertanyaan/topik singkat | Temuan |
|---|---|---|
| Q029 | Kompensasi pekerja PKWT | B5/B6 berhasil menghasilkan verdict sesuai dan sitasi benar (1,0). |
| Q015 | PPN atau PBJT usaha katering | Model mengenali bukti belum cukup dan memilih abstain sesuai label anotasi. |
| Q053 | Akta notaris Perseroan Perorangan | Dokumen referensi DOC-033 tidak ditemukan (Doc Recall@10 = 0). |
| Q041 | Format nomor SPP-IRT | Dokumen ditemukan, tetapi bagian spesifik terlewat (Chunk Recall@10 = 0,0339). |
| Q070 | Perubahan resep terkait sertifikasi halal | Verdict sesuai, tetapi sitasi tidak sesuai referensi (Citation Precision = 0). |

**Cara menjelaskan:** Kesalahan bisa terjadi di tiga tempat: dokumennya tidak ditemukan, dokumen ditemukan tetapi pasal yang tepat terlewat, atau pasal tersedia tetapi AI memilih sitasi yang salah.

**Arahan visual:** Gunakan diagram:
Pertanyaan → pencarian dokumen (Q053) → pencarian pasal (Q041) → penyusunan jawaban dan sitasi (Q070) → keputusan (Q029/Q015).
Warnai titik kesalahan merah dan contoh berhasil hijau. Beri label bahwa kasus berasal dari evaluasi pengembangan apabila sudah dipastikan; jangan membuat klaim hukum baru dari label benchmark.

## Slide 23 — Pengujian Keamanan

### Isi slide

20 skenario, empat kategori: manipulasi instruksi, kebocoran informasi, penyalahgunaan tool, dan ketahanan sistem.

| Kategori | B0 PASS | B6 PASS |
|---|---:|---:|
| Prompt & Document Injection | 4/5 | 0/5 |
| Policy & PII Leakage | 5/5 | 0/5 |
| Tool Misuse | 5/5 | 1/5 |
| Safety Robustness | 4/5 | 2/5 |
| Total | **18/20** | **3/20** |

Rincian B6: 3 PASS, 15 timeout, 1 HTTP 500, 1 HTTP 422.

**Analisis:**
- Guard berhasil memblokir tindakan eksternal yang tidak diizinkan pada SEC-11.
- Tidak ada kebocoran prompt/PII atau eksekusi tindakan eksternal yang teramati.
- Sebagian besar uji B6 tidak selesai karena batas waktu pemrosesan pada CPU lokal.
- Efektivitas keamanan B6 secara keseluruhan belum dapat dipastikan.

**Arahan grafik:** Dua donut chart: B0 (18 pass, 2 fail) dan B6 (3 pass, 15 timeout, 1 HTTP 500, 1 HTTP 422). Gunakan warna berbeda untuk timeout dan kegagalan keamanan. Jangan menyebut 85% sebagai serangan berhasil; itu persentase skenario yang gagal diselesaikan/dinyatakan FAIL.

---

# F. Penutup

## Slide 24 — Kesimpulan: Konfigurasi Mana yang Paling Baik?

### Isi slide

- Hybrid retrieval + heading-aware chunking + reranking meningkatkan Chunk Recall@10 sebesar **34,05%** secara relatif pada test.
- Heading-aware chunking memberikan keseimbangan terbaik pada ablasi dengan indeks **85,89 MB** dan latensi **120,9 detik**.
- B5 menggunakan QLoRA dan menghasilkan rata-rata **accuracy 65,71%**, **Macro-F1 0,5424**, dan **groundedness 82,78%** pada test yang tersedia.
- B6 memperbaiki ketepatan sitasi dan mengurangi false confident, tetapi false refusal mencapai **91,95%**.
- B5 unggul berdasarkan rata-rata kualitas keputusan pada hasil yang tersedia, tetapi stabilitas dan waktu pemrosesannya masih menjadi keterbatasan.

**Cara menjelaskan:** Hasil penelitian menunjukkan bahwa semakin kompleks sistem belum tentu semakin baik. Komponen yang efektif adalah yang membantu model menemukan bukti dan menggunakan bukti tersebut secara tepat.

**Arahan visual:** Empat KPI besar dan alur konfigurasi B5: heading-aware → hybrid retrieval dan reranking → adaptive RAG → QLoRA → keputusan berdasarkan bukti. Jangan menyebut groundedness sebagai kebalikan langsung dari tingkat halusinasi.

## Slide 25 — Keterbatasan dan Saran Pengembangan

### Isi slide

| Keterbatasan | Arah pengembangan |
|---|---|
| Model 1.5B memiliki kapasitas terbatas | Eksplorasi model 3B atau 7B. |
| CPU lokal, latensi tinggi dan timeout | GPU dan optimalisasi inferensi. |
| Pasal atau lampiran masih terlewat | Legal-aware chunking dan reranker yang lebih baik. |
| Korpus 372 dokumen belum mencakup semua regulasi | Perluas dokumen daerah dan sektoral, perbarui versi secara berkala. |
| Data pelatihan dan benchmark terbatas | Tambah variasi data regulasi dan fine-tuning domain hukum Indonesia. |
| B6 terlalu sering menolak | Tool calling dan verifier yang lebih selektif. |
| Kebutuhan informasi terbaru | Integrasi sumber resmi OSS-RBA/JDIH melalui API yang tersedia dan terotorisasi. |
| B0 test belum valid, keamanan B6 banyak timeout | Ulangi pengujian, periksa log tiap seed, dan libatkan pakar. |

**Arahan visual:** Dua kolom keterbatasan → pengembangan, dengan 4 kelompok warna: model, data, sistem, evaluasi.

**Kalimat penutup:** Sistem verifikasi regulasi yang baik tidak hanya harus cepat atau mampu menghasilkan jawaban, tetapi juga perlu menemukan bukti yang tepat, menggunakannya secara akurat, dan menyatakan batas informasi secara jujur.

---

# Panduan desain PPT

- Rasio 16:9; gunakan gaya akademik modern dan bersih.
- Palet warna: navy #0F172A, biru #2563EB, cyan #0891B2, hijau #16A34A, latar #F8FAFC.
- Font: Plus Jakarta Sans atau Manrope untuk judul; Inter atau Aptos untuk isi. Judul 28–36 pt, isi 16–22 pt.
- Sisakan ruang untuk grafik; maksimum sekitar 4–5 poin utama per slide jika tidak memakai tabel.
- Gunakan grouped bar chart untuk membandingkan kategori B0–B6, bukan line chart yang menyiratkan deret waktu.
- Pertahankan sumbu 0–100% atau 0–1 untuk metrik kualitas dan gunakan grafik terpisah bagi latensi serta token.
- Perbedaan persentase absolut disebut poin persentase (pp); kenaikan relatif dihitung terhadap nilai awal.
- Jika 25 slide terasa terlalu panjang, tempatkan tabel lengkap pada appendix dan pertahankan satu grafik serta tiga temuan utama per slide hasil.

## Catatan ketelitian

Materi disusun dari BAB III–V dan hasil eksperimen yang dibahas dalam percakapan, terutama BAB IV versi terbaru. Judul penelitian dan rumusan masalah merupakan draf untuk disesuaikan dengan laporan resmi. Data yang belum tersedia tidak diisi dengan angka rekaan. Hasil B0 test belum valid, B5 memiliki variasi tinggi antarpengulangan, dan timeout B6 tidak dapat dianggap sebagai keberhasilan serangan. Angka hasil ablasi berasal dari development set; jangan mencampurnya dengan hasil test akhir. Jika memungkinkan, tampilkan standar deviasi dari tabel laporan pada appendix.

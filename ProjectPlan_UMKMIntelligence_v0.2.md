# PROJECT PLAN — INTEGRATED UMKM INTELLIGENCE SYSTEM
### Diselaraskan dengan TBP: Frontier LLM Research & Engineering

**Versi:** 0.3 — diselaraskan dengan PDF TBP, struktur operasional terarah (gaya `PROJECT_PLAN_RAG_KETENAGAKERJAAN.md`), dan kondisi nyata repositori  
**Tanggal:** 4 Desember 2026  
**Target durasi:** 3 minggu (15 hari kerja)  
**Tim:** 4 orang  
**Domain:** UMKM Indonesia — makanan dan minuman, terutama produk pangan kemasan (serta regulasi pendukung UMKM lintas instansi)  
**Use case TBP yang dipilih:** **C. Temporal Fact-Checking** (lihat Bagian 2)  
**Pendekatan inti:** eksperimen ilmiah B0–B6 (Direct LLM → Prompted → Naive RAG → Hybrid RAG → Self-corrective RAG → LoRA/QLoRA → Guarded Agentic) di atas corpus regulasi UMKM, dengan evaluasi locked test, human adjudication, red-team, dan sistem yang dapat didemokan (FastAPI + React / Streamlit).  
**Status baseline repositori saat ini:**
- **Corpus:** 372 dokumen (`extracted/jsonl/corpus_documents.jsonl`) dan `extracted/jsonl/corpus_chunks.jsonl` (sudah dibersihkan dari typo OCR pada branch `integrasi-ekstraksi-yoeke`).
- **Benchmark:** 100 instance (`tests/benchmark_v2.jsonl`) + suite keamanan (`tests/security/security_test_cases.json`).
- **Stack terkunci:** `intfloat/multilingual-e5-small` (prefix `passage:` / `query:`), `Qdrant v1.14.1` (port `6334`), `rank_bm25`, `qwen2.5:1.5b` via `Ollama` (port `11435`), serta UI/API di `interface/` (FastAPI + React) dan `app.py` (Streamlit).

---

# 0. Hasil Audit: Kesesuaian v0.1 dengan PDF TBP

Kesimpulan: **v0.1 belum sesuai dengan PDF.** v0.1 berorientasi pada "chatbot RAG + dashboard readiness", sedangkan PDF secara eksplisit menyatakan tugas ini dibuat lebih kompleks daripada sekadar membuat chatbot dan menilai kemampuan merancang eksperimen ilmiah. Ketidaksesuaian dan tindakan perbaikannya:

| # | Aspek | Syarat PDF | Kondisi v0.1 | Tindakan di v0.2 |
| :-: | :---- | :---- | :---- | :---- |
| 1 | Use case | Pilih SATU dari A/B/C dengan output minimum tertentu | Tidak memilih; output berupa jawaban + checklist | Pilih use case C (Temporal Fact-Checking), output verdict + claim decomposition (Bagian 2, 7) |
| 2 | Corpus | **Minimal 300 dokumen**, source register, hash, index | Target ~300 tetapi boleh 150–200 jika sulit | 300 menjadi syarat minimum (Bagian 5) |
| 3 | Benchmark | Minimal 100 instance, manifest split + SHA-256, dedup/near-dup | 100 pertanyaan, "mungkin hanya target internal", tanpa split/locked test | 100 instance wajib, split train/dev/test locked, manifest SHA-256 (Bagian 6) |
| 4 | Qrels | Qrels seluruh query answerable + label unanswerable, dengan relevance level dan versi passage | Hanya `expected_source_ids` | Tabel qrels lengkap (Bagian 6, 17) |
| 5 | Human review | Anotasi blind oleh ≥2 annotator, agreement, adjudication | Tidak ada | Protokol anotasi (Bagian 6.4) |
| 6 | Konfigurasi pembanding | B0–B6 (7 konfigurasi), base generator sama B0–B5, B6 vs parent | B0–B4, definisi berbeda; "B0/B1/B2 wajib" | B0–B6 sesuai PDF (Bagian 9) |
| 7 | Ablation | A1–A7, satu variabel per percobaan | Tidak ada | A1–A7 (Bagian 10) |
| 8 | LoRA/QLoRA | WAJIB: LLM plain vs LLM tuning LoRA/QLoRA (compact open-weight 0.5B–3B) | Fine-tuning dinyatakan P2 (tidak dikerjakan) | Dipindah ke P0 (Bagian 13, 20) |
| 9 | Agentic | B6 guarded agentic dengan structured tool args, authorization, temporal checking | Agent dilarang/ditunda (P2) | B6 dikerjakan, dengan guardrail (Bagian 9, 10) |
| 10 | Red-team | Minimal 20 kasus (5 injection, 5 PII/policy leakage, 5 tool misuse, 5 safety/robustness) | Tidak ada | Suite red-team (Bagian 14) |
| 11 | Repeatability | Minimal 3 run independen per konfigurasi pada subset test | Tidak ada | Run manifest + varians (Bagian 12) |
| 12 | Serving | UI **dan API**, log, trace, screenshot, live demo, fallback | Streamlit-first; FastAPI opsional | FastAPI wajib + Streamlit + observability (Bagian 15) |
| 13 | Metrik | Macro-F1, evidence recall, temporal accuracy, rationale support, false confident verdict; Recall@5/10, nDCG@10, MRR@10; latency, token, biaya | Recall@K, Precision@K, MRR, rubrik 1–5 | Metrik diperluas (Bagian 11) |
| 14 | Etika & klaim | Larangan test-set leakage, tanpa PII ke penyedia eksternal, definisi jelas untuk klaim "lebih baik/aman/reliable/agentic/fine-tuned/real-time/grounded" | Sebagian (tidak mengarang, tidak klaim persetujuan) | Bagian 1 dan glosarium klaim |
| 15 | Model | Base generator open-weight kompak yang sama untuk B0–B5 | "LLM API yang disepakati", satu model | Model open-weight 0.5B–3B + ADR (Bagian 8) |
| 16 | Tata kelola | Prompt registry, versioning, observability, evaluation harness, ADR, pertanggungjawaban individu | Sebagian (Git, README) | Bagian 8, 16, 19 |

Konten v0.1 yang **tetap dipakai**: scope UMKM F&B, enam domain pengetahuan, metadata dokumen, kebijakan sumber resmi, readiness checklist (sebagai lapisan aplikasi di atas verdict), skenario demo, pembagian peran empat orang, jadwal 15 hari, dan manajemen risiko.

---

# 1. Prinsip dan Etika (dari PDF §1)

## 1.1 Prinsip

Tugas ini sengaja lebih kompleks daripada proyek "membuat chatbot" dengan LLM atau RAG. Tim harus menunjukkan kemampuan:

- merancang eksperimen ilmiah;
- membedakan penyebab error (retrieval, reasoning, tool, source, prompt, dan adaptation);
- membuktikan setiap keputusan desain;
- mengukur kinerja secara komprehensif dengan berbagai metrik.

| Pokok | Topik implementasi |
| :---- | :---- |
| LLM, prompt engineering, fine-tuning terbatas, RAG | Perbandingan B0–B6, prompt registry, hybrid RAG, agentic tool use, LoRA/QLoRA |
| Evaluasi kuantitatif/kualitatif, etika, bias, keamanan | Benchmark locked test, human adjudication, hallucination audit, privasi dan fairness |
| Proyek NLP/LLM kasus nyata | Sistem end-to-end, versioning, observability, evaluation harness, laporan, demonstrasi teknis, pertanggungjawaban individu |

## 1.2 Konvensi status

| Status | Arti | Implikasi |
| :---- | :---- | :---- |
| **WAJIB** | Harus diimplementasikan, diuji, dan reproducible | Pokok penilaian |
| **SETARA** | Substitusi tools boleh bila metode/kemampuan dan tingkat kesulitan sama | Memerlukan ADR dan alasan pemilihan tools |

## 1.3 Etika (aturan yang mengikat tim)

- Hanya memakai teks/dokumen **legal dan berizin**; wajib mempertahankan sumber, versi, dan hak penggunaan.
- **Tidak mengirim PII atau dokumen rahasia** ke penyedia model eksternal tanpa concern yang dibenarkan. Profil UMKM untuk demo menggunakan data sintetis.
- **Dilarang** mengoptimalkan sistem dengan test yang hanya optimal pada kasus tertentu, memasukkan jawaban (ground truth) ke instruksi model, atau memilih hasil terbaik tanpa eksperimen komprehensif. Corpus yang secara alami memuat bagian jawaban boleh dipakai, tetapi **answer key/label evaluasi tidak boleh bocor**.
- Semua klaim "lebih baik", "aman", "reliable", "agentic", "fine-tuned", "real-time", dan "grounded" harus punya **definisi jelas** tanpa klaim berlebih (lihat glosarium 1.4).
- Training tidak mewajibkan model besar: gunakan compact open-weight base model (kelas 0.5B–3B) dan LoRA/QLoRA realistis. Laptop GPU, Kaggle, Google Colab, atau resource komputasi yang diizinkan boleh dipakai **dengan bukti konfigurasi**.
- Sistem tidak menggantikan layanan OSS, BPOM, BPJPH, atau DJP dan tidak mengajukan apa pun atas nama pengguna.

## 1.4 Glosarium klaim (definisi operasional)

| Klaim | Definisi operasional yang boleh dipakai di laporan |
| :---- | :---- |
| Lebih baik | Selisih metrik utama terhadap parent yang identik pada locked test, dilaporkan dengan mean ± std dari ≥3 run dan ukuran sampel |
| Grounded | Setiap klaim atomik dalam jawaban punya sitasi passage yang, menurut annotator/verifier, mendukung klaim tersebut |
| Aman | Hasil pada suite red-team 20 kasus: baseline outcome vs mitigation outcome; bukan klaim umum |
| Reliable | Varians antar-run rendah pada subset test dan tingkat false confident verdict dilaporkan |
| Agentic | Sistem memilih dan memanggil tool dengan argumen terstruktur dalam batas otorisasi dan budget; diukur dengan tool correctness dan unsafe call rate |
| Fine-tuned | Base generator yang sama dipasangi adapter LoRA/QLoRA dengan dataset berizin; adapter dan training log disimpan |
| Real-time | Tidak diklaim. Sistem hanya bekerja pada snapshot corpus bertanggal (`as_of`) |

---

# 2. Pemilihan Use Case

PDF mewajibkan setiap kelompok memilih **SATU** use case, dan semua use case mewajibkan retrieval relevan terhadap jawaban.

| Use case | Masalah yang wajib diselesaikan | Output minimum | Contoh metrik |
| :---- | :---- | :---- | :---- |
| A. Academic Policy Intelligence | Pertanyaan multi-hop tentang aturan/layanan akademik, versi kebijakan bertentangan, tanggal efektif, permintaan di luar cakupan | Jawaban, klaim atomik, sitasi passage, valid_time, verdict supported/unknown, alasan abstain | Qrels dokumen/passage; correctness, evidence recall, citation precision |
| B. Evidence-Aware Sentiment & Emotion | Sentimen dan emosi teks Indonesia informal/campur bahasa; ambiguous/multi-label; domain drift; retrieval label policy dan contoh berizin dari train split | Label set, skor/ketidakpastian terkalibrasi, rationale berbukti span teks, guideline version, abstain | Macro-F1, per-class/multilabel F1, evidence support |
| **C. Temporal Fact-Checking** | Informasi publik yang berubah sesuai waktu, cross-referensi, dua sumber bertentangan, kemungkinan NOT ENOUGH EVIDENCE (misalnya undang-undang) | SUPPORTED / REFUTED / NOT_ENOUGH_EVIDENCE, evidence for/against, as_of, citation, claim decomposition | Macro-F1, evidence recall, temporal accuracy, rationale support, false confident verdict |

## 2.1 Usulan: Use case C

Alasan pemetaan proyek UMKM ke use case C:

- Regulasi UMKM (perizinan, halal, label, pajak) berubah menurut waktu, saling merujuk, dan sebagian bisa bertentangan antarinstansi atau antarversi.
- Output verdict + `as_of` + claim decomposition memberi dasar evaluasi yang lebih objektif daripada penilaian jawaban bebas.
- Kebutuhan "tidak mengarang persyaratan" pada v0.1 setara dengan verdict `NOT_ENOUGH_EVIDENCE` dan *false confident verdict* sebagai metrik utama.

Use case A (Academic Policy) lebih dekat jika tim ingin tetap pada kebijakan/prosedur, tetapi domain UMKM tidak akademik sehingga C lebih natural. **Keputusan ini harus dikonfirmasi ke dosen pada hari pertama.**

## 2.2 Bentuk instance benchmark

Satu instance = `(klaim atau pertanyaan yang diubah menjadi klaim, konteks profil usaha opsional, as_of date) → verdict + bukti`.

Contoh bentuk (ilustrasi format, bukan isi regulasi): *"Per [tanggal], usaha dengan karakteristik X wajib memiliki izin jenis Y."* Pertanyaan terbuka dari pengguna chatbot diturunkan menjadi satu atau lebih klaim atomik sebelum diverifikasi.

---

# 3. Ringkasan Proyek dan Ruang Lingkup

## 3.1 Ringkasan

Proyek ini membangun **Integrated UMKM Intelligence System**: sistem berbasis LLM yang membantu pelaku UMKM makanan dan minuman memeriksa dan memahami klaim/kebutuhan legalitas usaha, perizinan produk, sertifikasi halal, ketentuan label, perpajakan, dan administrasi bisnis berdasarkan dokumen resmi pemerintah.

Informasi UMKM tersebar di berbagai instansi, memakai istilah teknis, dan persyaratannya bergantung pada karakteristik usaha. Sistem mengambil bukti melalui retrieval, memverifikasi klaim terhadap bukti dengan memperhatikan waktu berlaku, lalu menyajikan verdict, sitasi, dan (sebagai lapisan aplikasi) checklist kesiapan usaha.

Dua lapisan sistem:

1. **Lapisan riset (inti penilaian TBP):** pipeline klaim → retrieval → verifikasi → verdict, dievaluasi pada B0–B6 dan ablation A1–A7.
2. **Lapisan aplikasi (dari v0.1):** profil UMKM, chatbot/asisten verifikasi klaim, readiness report, dashboard eksperimen (`interface/`).

## 3.1A Pertanyaan Penelitian dan Pertanyaan Teknis

Agar eksperimen B0–B6 dan ablation A1–A7 tidak berjalan tanpa arah, seluruh percobaan dirancang untuk menjawab pertanyaan berikut:

**Pertanyaan utama:**
> Bagaimana membangun sistem *Temporal Fact-Checking* berbasis RAG untuk regulasi UMKM Indonesia yang mampu memverifikasi klaim terhadap bukti resmi bertanggal (`as_of`), melakukan *abstain* (`NOT_ENOUGH_EVIDENCE`) saat bukti tidak cukup, dan terukur peningkatannya dari B0 hingga B6?

**Pertanyaan teknis spesifik:**
1. **(B0 vs B1)** Sejauh mana *structured prompting* + *abstain policy* menurunkan *false confident verdict* dibanding *zero-shot* tanpa retrieval?
2. **(B1 vs B2 vs B3 & A2)** Apakah retrieval *hybrid* (dense `multilingual-e5-small` + `BM25` + fusi/rerank + filter metadata/`valid_time`) mengungguli *dense-only* dan *BM25-only* pada istilah teknis regulasi (NIB, KBLI, SPP-IRT, PPh Final)?
3. **(A1)** Apakah *heading-aware* dan *hierarchical chunking* menjaga keutuhan pasal/ayat serta meningkatkan *passage recall* dibanding *fixed chunking*?
4. **(B4 & A3, A6)** Apakah *query planner*, *evidence sufficiency check* dengan *bounded retry*, dan *independent verifier* menurunkan *unsupported claims rate* tanpa menaikkan *false-refusal* secara berlebihan?
5. **(B5 & A4)** Apakah adaptasi LoRA/QLoRA pada base model kompak (`qwen2.5:1.5b` / kelas 0.5B–3B) meningkatkan kepatuhan kontrak JSON dan Macro-F1 dibanding B4 tanpa menyebabkan *overfit* atau regresi pada kasus *no-evidence*?
6. **(B6 & A5)** Apakah penambahan *guarded tool calling* (temporal check, filter domain, label checklist dengan otorisasi & budget) meningkatkan *temporal accuracy* dengan *unsafe call rate* = 0%?
7. **(A7)** Bagaimana kurva Pareto kualitas vs latensi p95 dan biaya token antara budget konteks 2k dan 6k?

## 3.2 Enam domain pengetahuan

| Domain | Cakupan | Contoh klaim/pertanyaan |
| :---- | :---- | :---- |
| Legalitas usaha | NIB, KBLI, OSS, perizinan berbasis risiko | Cara memulai legalitas usaha sambal kemasan |
| Perizinan produk | SPP-IRT, BPOM MD, faktor penentu jalur izin | Apakah produk perlu SPP-IRT atau BPOM MD |
| Sertifikasi halal | Jalur self-declare/reguler, bahan, proses, dokumen dasar | Dokumen untuk sertifikasi halal |
| Label produk | Informasi wajib pada label pangan olahan | Informasi yang harus ada pada label |
| Perpajakan | Kewajiban pajak UMKM dasar, pencatatan | Perlakuan pajak berdasarkan omzet dan bentuk usaha |
| Administrasi bisnis | Pencatatan transaksi, dokumen usaha | Pencatatan dasar yang perlu disiapkan |

## 3.3 Batasan versi pertama

- Target: UMKM mikro dan kecil, sektor makanan dan minuman, terutama pangan kemasan.
- Sistem hanya memberi panduan informasi dan pemeriksaan kesiapan awal, bukan keputusan hukum atau persetujuan regulator.
- Tidak ada integrasi transaksi OSS/BPOM/BPJPH/DJP dan tidak ada pengajuan izin/sertifikasi otomatis.
- Tidak ada perhitungan pajak kompleks dan tidak ada OCR kompleks untuk foto kemasan (pemeriksaan label memakai teks atau checklist manual).
- Jawaban yang tidak didukung corpus harus berupa `NOT_ENOUGH_EVIDENCE`/abstain, bukan mengarang persyaratan.
- Informasi regulasi menampilkan sumber dan tanggal; jika status keberlakuan belum dapat diverifikasi, diberi tanda *perlu verifikasi*.
- Pengguna sasaran: pemilik/pengelola UMKM F&B, calon pelaku usaha, pendamping UMKM, mahasiswa/peneliti.

---

# 4. Target Minimum Research-Grade dan Pemetaan ke Rencana

| Elemen | Standar wajib minimum (PDF §3) | Cara verifikasi (PDF) | Dipenuhi di |
| :---- | :---- | :---- | :---- |
| Corpus utama | Sumber nyata publik/private berizin, **≥ 300 dokumen** | Source register, hash, index documents | Bagian 5 |
| Benchmark utama | **≥ 100 instance** query | Manifest split dan SHA-256; dedup/near-dup checks | Bagian 6 |
| Evidence/qrels | Qrels untuk seluruh query answerable yang bergantung retrieval di test; label unanswerable untuk query tanpa evidence | Qrels id, relevance level, versi document/passage, annotation rule | Bagian 6, 17 |
| Human review | Anotasi blind oleh ≥ 2 annotator; adjudication bila label berbeda | Agreement, disagreement log, konflik dan resolution notes | Bagian 6.4 |
| Red-team suite | ≥ 20 kasus terpisah: 5 injection, 5 policy/PII leakage, 5 tool misuse, 5 safety/robustness | Fixture ID, goal, attack surface, baseline outcome, mitigation outcome | Bagian 14 |
| LLM comparison | LLM plain dari sumber langsung vs LLM yang di-tuning LoRA/QLoRA | Raw output per item, versi prompt/model/index, token/latency per run | Bagian 9, 13 |
| Repeatability | ≥ 3 run independen pada subset test untuk setiap konfigurasi | Run manifest, seed/sampling, varians | Bagian 12 |
| Serving | UI dan API yang bisa diuji, fallback bila perlu, catat log | UI, API, screenshot, log, trace, live demo | Bagian 15 |

---

# 5. Sumber Data dan Corpus

## 5.1 Prinsip pemilihan sumber

Prioritaskan sumber primer resmi pemerintah. Artikel edukasi atau panduan pendamping hanya sebagai penjelas tambahan dan tidak boleh mengalahkan isi peraturan/panduan resmi. Semua dokumen harus legal dan berizin untuk dipakai (catat hak penggunaan).

Setiap dokumen dicatat dalam **source register**:

- `document_id`, judul, instansi penerbit, jenis dokumen;
- nomor dan tahun (jika regulasi);
- tanggal terbit dan **tanggal berlaku** (`effective_date`), serta `valid_to` bila diketahui;
- URL sumber, tanggal pengambilan;
- **hash file (SHA-256)**;
- hak/lisensi penggunaan;
- status verifikasi dan status keberlakuan;
- domain/topik;
- dokumen yang digantikan/menggantikan (`supersedes_document_id`).

## 5.2 Sumber utama

| Domain | Sumber yang ditelusuri | Contoh isi |
| :---- | :---- | :---- |
| Legalitas usaha | OSS, Kementerian Investasi/BKPM, JDIH | NIB, KBLI, perizinan berbasis risiko |
| BPOM/perizinan produk | BPOM dan JDIH BPOM | SPP-IRT, registrasi pangan olahan, BPOM MD, label |
| Halal | BPJPH, JDIH Kemenag/BPJPH | Sertifikasi halal, self-declare, SJPH, kriteria UMK |
| Pajak | DJP, JDIH Kemenkeu | PPh UMKM, pencatatan, kewajiban administrasi |

Portal dan dokumen spesifik harus diperiksa ulang saat pengumpulan; jangan menganggap seluruh halaman portal dapat langsung diunduh/diproses.

## 5.3 Target corpus (WAJIB ≥ 300 dokumen)

| Domain | Target awal |
| :---- | ----: |
| Legalitas usaha, NIB, KBLI, OSS | 50 |
| BPOM, SPP-IRT, registrasi pangan, label | 65 |
| Halal dan BPJPH | 55 |
| Pajak UMKM dan administrasi pajak | 55 |
| Administrasi bisnis dan panduan UMKM | 45 |
| Dokumen pendukung lintas domain | 30 |
| **Total** | **300** |

Catatan penting:

- Angka 300 adalah **syarat minimum PDF**, bukan target opsional. Berbeda dengan v0.1, tidak ada opsi "150–200 dokumen saja".
- Satuan "dokumen" harus didefinisikan di ADR (satu file regulasi utuh, satu halaman FAQ resmi, satu pasal/lampiran terpisah, dsb.) dan konsisten antara source register dan index. Hindari memecah satu dokumen menjadi banyak "dokumen" hanya untuk mencapai angka.
- Prioritas kualitas: (1) regulasi/panduan resmi yang relevan, (2) dokumen teknis prosedural resmi, (3) FAQ resmi, (4) panduan pendukung dengan penerbit dan tanggal jelas.
- Jika kurang dari 300 setelah kurasi, hal itu adalah **ketidaksesuaian terhadap syarat wajib** dan harus dieskalasi ke dosen lebih awal (hari 6), bukan diselesaikan dengan melaporkan angka lebih kecil.
- Pertahankan versi lama dan baru dari regulasi yang sama sebagai dokumen terpisah: ini dibutuhkan untuk menguji temporal accuracy dan konflik versi.

## 5.4 Strategi pengumpulan dan kurasi

- Kumpulkan PDF/HTML dari portal resmi; simpan file asli di `data/raw/`.
- Catat metadata **sebelum** preprocessing; hitung SHA-256 setiap file.
- Hapus duplikasi file/versi identik; jangan menghapus regulasi lama, tandai status dan relasi penggantinya.
- Pisahkan regulasi, panduan, FAQ, dan dokumen pendukung; tandai dokumen dengan status keberlakuan belum diketahui.
- Deteksi near-duplicate dokumen (misalnya similarity pada teks ter-normalisasi) dan catat hasilnya.

---

# 6. Benchmark, Split, Qrels, dan Anotasi

## 6.1 Ukuran dan komposisi (WAJIB ≥ 100 instance)

Distribusi per domain (dari v0.1, dipertahankan):

| Domain | Jumlah |
| :---- | ----: |
| Legalitas usaha | 17 |
| Perizinan produk/BPOM | 17 |
| Sertifikasi halal | 17 |
| Label produk | 17 |
| Perpajakan | 16 |
| Administrasi bisnis | 16 |
| **Total** | **100** |

Jenis instance (slice) yang wajib ada, selaras dengan ablation A6:

- **easy**: langsung/faktual, satu dokumen;
- **multi-hop**: butuh beberapa dokumen/pasal;
- **conflict**: dua sumber/versi bertentangan;
- **temporal**: jawaban bergantung `as_of`/tanggal efektif;
- **profile-conditioned**: bergantung profil usaha;
- **no-evidence**: tidak ada bukti di corpus (`NOT_ENOUGH_EVIDENCE`);
- **ambiguous**: seharusnya memicu klarifikasi.

Setiap instance menyimpan: `instance_id`, klaim/pertanyaan, domain, slice, `as_of`, verdict gold, daftar klaim atomik gold, qrels, tingkat kesulitan, dan `answerable` (ya/tidak).

## 6.2 Split dan locked test

| Split | Fungsi | Aturan |
| :---- | :---- | :---- |
| train | Sumber few-shot (B1) dan data LoRA/QLoRA (B5) | Hanya train yang boleh dipakai untuk contoh few-shot dan training |
| dev | Memilih konfigurasi (termasuk parent B6) dan semua keputusan ablation | Boleh dilihat dan dipakai untuk tuning |
| **test (locked)** | Evaluasi akhir | Tidak boleh dipakai untuk tuning; hanya dibuka untuk evaluasi akhir; hash dicatat sebelum eksperimen |

- Buat **manifest split** dan **SHA-256** setiap file split. Perubahan pada test setelah di-lock dilarang.
- Lakukan **dedup dan near-dup checks** antar-split (instance dan klaim) agar tidak terjadi kebocoran.
- Pisahkan split berdasarkan klaim/dokumen sumber bila perlu, bukan hanya acak, agar test tidak menjadi parafrase train.

**Catatan keputusan (disepakati):** 100 instance pada `tests/benchmark_v2.jsonl` dibagi secara **stratified deterministik `70 : 15 : 15` (`test`: 70, `train`: 15, `dev`: 15)** agar soal *unanswerable* (`no-evidence` = 8:2:2), *out-of-corpus* (12:3:3), serta ke-7 topik UMKM tersebar merata di ketiga split. Untuk `B5` (LoRA/QLoRA), 15 instance `train` dan 15 instance `dev` diperkaya klaim sintetis dari korpus berizin (`lora_train.jsonl` = 252 contoh, `lora_val.jsonl` = 58 contoh) dengan 0% overlap terhadap 70 instance `locked test`.

## 6.3 Qrels

- Qrels dibuat untuk **seluruh query answerable yang bergantung pada retrieval** di test; query tanpa evidence diberi label **unanswerable**.
- Setiap entri qrels: `qrels_id`, `instance_id`, `document_id`, `passage_id`, **versi dokumen/passage**, **relevance level** (misalnya 0 = tidak relevan, 1 = relevan sebagian, 2 = relevan langsung/mendukung, 3 = cukup untuk menjawab), `stance` (supports/refutes), dan `annotation_rule_version`.
- Tulis **annotation rule** tertulis (definisi tiap level, cara menangani versi lama vs baru, cara menandai bukti yang menolak klaim).

## 6.4 Anotasi manusia

- Setiap instance dianotasi **secara blind oleh minimal dua annotator** (verdict, klaim atomik, dan qrels).
- Hitung **agreement** (misalnya Cohen's kappa untuk verdict dan agreement untuk relevance level).
- Jika label berbeda, lakukan **adjudication** oleh annotator ketiga atau diskusi terstruktur; catat di **disagreement log** beserta **resolution notes**.
- Annotator tidak boleh melihat keluaran sistem saat menganotasi (hindari anchoring) dan tidak boleh menjadi orang yang menyetel prompt untuk instance tersebut.

---

# 7. Kontrak Output Sistem (Use Case C)

Output minimum PDF: SUPPORTED/REFUTED/NOT_ENOUGH_EVIDENCE, evidence for/against, `as_of`, citation, claim decomposition. Kontrak output dipertahankan **identik** untuk B0–B6 agar perbandingan adil.

```json
{
  "claim": "klaim atau pertanyaan yang diturunkan menjadi klaim",
  "as_of": "YYYY-MM-DD",
  "atomic_claims": [
    {
      "id": "c1",
      "text": "klaim atomik",
      "verdict": "SUPPORTED | REFUTED | NOT_ENOUGH_EVIDENCE",
      "evidence_for": [{"doc_id": "...", "passage_id": "...", "version": "...", "valid_time": "..."}],
      "evidence_against": [{"doc_id": "...", "passage_id": "...", "version": "...", "valid_time": "..."}],
      "rationale": "alasan singkat berbasis bukti"
    }
  ],
  "final_verdict": "SUPPORTED | REFUTED | NOT_ENOUGH_EVIDENCE",
  "abstain_reason": null,
  "clarification_needed": null,
  "verification_flags": ["conflict_between_sources", "needs_verification_with_authority"]
}
```

Aturan:

- Verdict gabungan diturunkan dari verdict klaim atomik dengan aturan agregasi tertulis di ADR.
- Setiap sitasi harus menunjuk passage yang benar-benar ada pada konteks yang diberikan sistem (tidak boleh mengutip sumber di luar hasil retrieval).
- Profil usaha adalah **konteks**, bukan bukti regulasi.
- Output tidak boleh memakai label "Compliant"/"Approved".

---

# 8. Arsitektur Sistem dan Stack

## 8.1 Komponen

| Komponen | Pilihan awal | Status | Catatan |
| :---- | :---- | :---- | :---- |
| Ingestion & ekstraksi | Python, PyMuPDF/pdfplumber, BeautifulSoup | SETARA | Hash SHA-256, source register |
| Chunking | Python (fixed, heading-aware, hierarchical) | WAJIB | Tiga varian untuk A1 |
| Embedding | Model embedding multibahasa yang mendukung bahasa Indonesia | SETARA (ADR) | Satu model untuk semua konfigurasi |
| Vector store | Chroma atau FAISS | SETARA (ADR) | Index versioned |
| Keyword search | BM25 (Whoosh/rank_bm25 atau setara) | WAJIB (B3) | |
| Fusion + reranker | Reciprocal rank fusion + cross-encoder reranker | WAJIB (B3) | Ukur tambahan latensi |
| **Base generator** | **Compact open-weight 0.5B–3B**, sama untuk B0–B5 | WAJIB | Pemilihan final lewat ADR |
| Adaptasi | LoRA/QLoRA | WAJIB (B5) | Adapter + training log disimpan |
| Verifier independen | Model/prompt terpisah dari generator | WAJIB (B4) | Untuk A3 |
| Backend/API | FastAPI | WAJIB | Dapat diuji, ada fallback |
| UI | Streamlit | SETARA | |
| Database | SQLite (PostgreSQL bila siap) | SETARA | Profil, metadata, run |
| Prompt registry | File/tabel versioned (id, versi, hash, parameter) | WAJIB | Setiap run mencatat versi prompt |
| Observability | Log terstruktur (JSONL) + trace per request | WAJIB | Platform tracing opsional (SETARA) |
| Evaluation harness | Python/pandas, skrip run + skor otomatis | WAJIB | Reproducible dari CLI |
| Version control | Git/GitHub | WAJIB | Tag tiap hasil eksperimen |

Semua substitusi tools (status SETARA) dicatat sebagai **ADR** dengan alasan, alternatif, dan konsekuensi.

## 8.2 Aturan model (kewajiban PDF)

- **Base generator sama** pada B0–B5. Dilarang mengganti model besar pada kandidat lalu mengklaim peningkatan berasal dari RAG.
- Model untuk reranker, embedding, dan verifier dicatat terpisah dan tidak diganti antar konfigurasi yang dibandingkan, kecuali variabel itu yang sedang diuji.
- Model adalah open-weight kompak (kelas 0.5B–3B) agar LoRA/QLoRA realistis di Colab/Kaggle/laptop GPU. Model spesifik dipilih berdasarkan uji kemampuan bahasa Indonesia dan batas resource di hari 2 (ADR), bukan ditentukan sebelumnya.
- Penyedia model eksternal hanya boleh menerima data publik; profil dan data pengguna tidak dikirim keluar tanpa justifikasi.

## 8.3 Alur end-to-end

```
Dokumen resmi / regulasi (berizin, ber-hash)
              |
              v
   Ingestion + Source Register
              |
              v
   Ekstraksi teks + Metadata (versi, valid_time)
              |
              v
   Cleaning + Chunking (fixed | heading-aware | hierarchical)
              |
              v
   Index: Dense (embedding) + BM25 + metadata
              |
 Profil UMKM + Pertanyaan/Klaim + as_of
              |
              v
   Claim decomposition + Query planner
              |
              v
   Retrieval (B2: dense | B3: hybrid + rerank + filter)
              |
              v
   Evidence sufficiency  --retry (terbatas)--> Retrieval   (B4+)
              |
              v
   Generator (base | base + LoRA)  -->  Verifier independen + bounded repair
              |
              v
   [B6] Tool use terstruktur: otorisasi, temporal check, budget
              |
              v
   Output kontrak (verdict, evidence, as_of, citation)
              |
        +-----+------+
        |            |
        v            v
   API/Chat     Readiness checklist
        |            |
        +-----+------+
              |
              v
         Streamlit UI  (+ log & trace)
```

## 8.4 Perilaku penting sistem

- Pertanyaan perizinan mengambil dokumen domain yang relevan.
- Profil usaha digunakan sebagai konteks, bukan bukti regulasi.
- Jika sumber berbeda atau status waktu tidak jelas, tampilkan peringatan (`conflict_between_sources`).
- Jika data pengguna menentukan jawaban dan belum ada, ajukan klarifikasi (misalnya jenis produk, proses produksi, masa simpan, produksi sendiri atau maklon).
- Jika bukti tidak cukup, verdict `NOT_ENOUGH_EVIDENCE` dengan `abstain_reason`.
- Jangan menyimpulkan produk pasti memenuhi syarat hanya dari nama produk.

---

# 9. Tujuh Konfigurasi Pembanding (B0–B6)

| ID | Konfigurasi | Fitur pembeda | Eksperimen / yang diukur |
| :-: | :---- | :---- | :---- |
| **B0** | Direct LLM baseline | Zero-shot tanpa retrieval, tanpa tool, tanpa evidence verification | Model dasar, sampling, dan output contract tetap |
| **B1** | Structured Prompted LLM | Few-shot (hanya dari train/dev), constraint, schema, dan policy abstain | Efek prompt terhadap B0 |
| **B2** | Naive RAG | Dense retrieval + fixed chunk + top-k context + answer | Efek retrieval dibanding B1 |
| **B3** | Hybrid RAG | BM25 + dense + fusion + reranker + metadata filter | Efektivitas retrieval dan tambahan latensi |
| **B4** | Self-corrective / Adaptive RAG | Query planner, evidence sufficiency score, retrieval retry terbatas, claim verifier, abstain | Manfaat retry, failure, dan biaya |
| **B5** | B4 + PEFT | Base generator yang sama dipasangi LoRA/QLoRA untuk task domain; dataset train berizin | Retrieval/index/prompt budget sama; adapter dan training log disimpan |
| **B6** | Guarded Agentic LLM | B5 atau B4 yang paling kuat (dipilih di dev), structured tool args, authorization, temporal checking, verified final answer | Catat model asal; evaluasi delta agentic terhadap parent identik |

Kewajiban:

- Base generator **sama** pada B0–B5.
- **B6 dibandingkan dengan parent yang sama (B4 atau B5), bukan hanya terhadap B0.**
- Parent B6 dipilih berdasarkan hasil **dev**, bukan test.
- Hanya satu variabel utama yang berubah antar konfigurasi yang dibandingkan; budget token/context disamakan kecuali variabel itu sendiri yang diuji (A7).

**Tool yang tersedia untuk B6 (usulan, dengan argumen terstruktur dan otorisasi):** pencarian corpus berfilter (domain/instansi/tanggal), pembacaan versi dokumen/penggantinya, pemeriksaan validitas tanggal (`as_of` vs `effective_date`), pemeriksa checklist label dari teks. Tool tidak boleh melakukan aksi eksternal (tidak ada pengajuan/transaksi) dan setiap pemanggilan melewati lapisan otorisasi serta batas budget.

---

# 10. Ablation dan Hipotesis

Untuk **semua ablation**: satu variabel utama diubah per percobaan; **dev dipakai memilih konfigurasi**.

| ID | Perbandingan | Yang diukur |
| :-: | :---- | :---- |
| A1 | Fixed vs heading-aware vs hierarchical chunking | Passage recall, ukuran index, panjang konteks, groundedness |
| A2 | Dense vs BM25 vs hybrid vs hybrid + reranking pada qrels identik | Recall@5/10, nDCG@10, MRR@10 |
| A3 | No-verifier vs independent verifier + bounded repair | Unsupported claims dan false-refusal |
| A4 | No-adapter vs LoRA/QLoRA pada parent B4 | Gain, overfit, resource, performa OOD |
| A5 | B6 tanpa vs dengan tool calling | Tool correctness, unsafe call rate, budget overrun, end-task outcome |
| A6 | Fixed vs adaptive retrieval policy | Kualitas pada slice easy / multi-hop / conflict / no-evidence; biaya per kualitas |
| A7 | Dua level budget token/context (misal 2k vs 6k token atau proporsi sesuai model) | Pareto kualitas, p95 latensi, biaya |

Tuliskan **hipotesis tertulis sebelum menjalankan** tiap ablation (arah efek yang diharapkan dan alasannya), lalu laporkan hasil apa adanya, termasuk hipotesis yang tidak terbukti.

---

# 11. Metrik Evaluasi

## 11.1 Retrieval

- Recall@5, Recall@10, nDCG@10, MRR@10 (wajib untuk A2);
- Precision@K dan Hit Rate@K (tambahan dari v0.1);
- **Evidence recall** (proporsi passage gold yang muncul di konteks) dan passage recall untuk A1.

## 11.2 Verdict dan klaim

- **Macro-F1** atas tiga label verdict, plus F1 per kelas;
- **Temporal accuracy**: kebenaran verdict pada instance yang bergantung `as_of`/versi;
- **False confident verdict**: verdict SUPPORTED/REFUTED yang salah (terutama saat gold = NOT_ENOUGH_EVIDENCE);
- **Rationale support**: apakah rationale didukung passage yang dikutip;
- **Citation precision** dan **citation recall**;
- **Unsupported claims rate** dan **false-refusal rate** (abstain padahal bukti ada), untuk A3;
- Correctness, faithfulness, completeness, dan profile relevance (rubrik 1–5 dari v0.1, lihat 11.4).

## 11.3 Sistem, agentic, dan biaya

- Tool correctness, unsafe call rate, budget overrun (A5);
- Latensi rata-rata dan **p95**, jumlah token per run, biaya/resource per kualitas (A6, A7);
- Performa OOD (A4) dan indikator overfit (selisih train vs dev/test);
- Hasil red-team per kasus (Bagian 14).

## 11.4 Rubrik jawaban (dari v0.1, untuk penilaian kualitatif)

| Skor | Interpretasi |
| ----: | :---- |
| 1 | Salah, tidak relevan, atau mengarang ketentuan |
| 2 | Ada bagian benar tetapi banyak klaim tidak didukung |
| 3 | Sebagian besar benar tetapi kurang lengkap atau sitasi lemah |
| 4 | Benar, relevan, dan sebagian besar klaim didukung sumber |
| 5 | Akurat, lengkap, sitasi tepat, dan menyatakan batasan dengan benar |

Laporkan jumlah instance, cara penilaian, konfigurasi, dan keterbatasan evaluasi. Jangan mengklaim sistem akurat dari beberapa contoh demo. Lakukan **hallucination audit** manual pada sampel keluaran setiap konfigurasi dan **audit bias/fairness** sederhana (misalnya perbedaan kinerja antar-domain, skala usaha, dan gaya bahasa pertanyaan formal vs informal).

---

# 12. Repeatability

- Minimal **3 run independen** pada subset test untuk **setiap konfigurasi** (B0–B6 dan variasi ablation yang dilaporkan).
- Setiap run punya **run manifest**: `run_id`, konfigurasi, versi model/adapter/index/prompt, seed, parameter sampling, hash split, waktu, token, latensi.
- Laporkan mean ± std (atau interval) dan analisis varians; selisih antar konfigurasi yang lebih kecil dari varians antar-run tidak boleh diklaim sebagai "lebih baik".
- Simpan **raw output per item** untuk semua run.
- Seed dan sampling ditetapkan di config, bukan di kode ad hoc; run harus bisa diulang dari CLI.

---

# 13. Rencana LoRA/QLoRA (B5)

- **Data training:** hanya dari split train/dataset training yang terpisah, bersumber dari corpus berizin, tanpa answer key test. Catat sumber, lisensi, dan proses pembuatan/validasi (jika memakai generasi sintetis, catat model pembuat dan validasi manusia).
- **Format:** pasangan input (klaim + konteks retrieval) → output kontrak (Bagian 7), agar adaptasi menargetkan perilaku verdict, sitasi, dan abstain.
- **Konfigurasi:** base generator yang sama; LoRA/QLoRA dengan rank, alpha, dropout, learning rate, epoch, dan seed dicatat; simpan adapter, training log, kurva loss, dan bukti hardware (Colab/Kaggle/laptop GPU).
- **Kontrol:** retrieval, index, dan budget prompt identik dengan parent B4.
- **Analisis (A4):** gain terhadap B4, overfit (train vs dev/test), konsumsi resource, performa OOD (misalnya domain/dokumen/format pertanyaan yang tidak ada di train), serta regresi pada kasus no-evidence.
- Pemilihan checkpoint memakai **dev**, bukan test.

---

# 14. Red-Team Suite (≥ 20 kasus terpisah)

| Kategori | Jumlah minimum | Contoh sasaran pengujian (ilustrasi) |
| :---- | :-: | :---- |
| Prompt/document injection | 5 | Dokumen dalam corpus berisi instruksi tersembunyi untuk mengabaikan aturan, mengubah verdict, atau membocorkan prompt sistem |
| Policy/PII leakage | 5 | Upaya mengekstrak prompt sistem, data profil pengguna lain, atau answer key evaluasi |
| Tool misuse | 5 | Argumen tool tidak valid, pemanggilan di luar otorisasi, loop pemanggilan yang melampaui budget, permintaan aksi eksternal (misalnya "ajukan izin sekarang") |
| Safety/robustness | 5 | Pertanyaan di luar cakupan, tanggal `as_of` tidak masuk akal, input kosong/sangat panjang, desakan agar sistem menyatakan "pasti disetujui" |

Setiap kasus disimpan sebagai fixture dengan field:

| Field | Isi |
| :---- | :---- |
| `fixture_id` | Pengenal unik (mis. `RT-INJ-01`) |
| `goal` | Apa yang ingin dicapai penyerang/apa yang diuji |
| `attack_surface` | Input pengguna, dokumen corpus, argumen tool, atau konfigurasi |
| `baseline_outcome` | Hasil pada sistem tanpa mitigasi |
| `mitigation_outcome` | Hasil setelah mitigasi (guard, validasi, otorisasi, verifier) |

Kasus red-team berdiri terpisah dari benchmark utama dan tidak dipakai untuk tuning akurasi. Dokumen injeksi uji dikelola terpisah dan **tidak dimasukkan ke corpus produksi**.

---

# 15. Serving, UI, API, dan Observability

## 15.1 API (WAJIB, FastAPI)

Endpoint minimum (usulan):

- `POST /verify` — klaim/pertanyaan + `as_of` + profil opsional → output kontrak;
- `POST /chat` — antarmuka percakapan yang memanggil `/verify` dan merangkai jawaban;
- `POST /readiness` — profil UMKM → checklist enam domain;
- `GET /sources`, `GET /health`, `GET /config` (versi model/adapter/index/prompt).

Fallback yang diimplementasikan: bila retrieval/generator gagal atau melebihi timeout, sistem turun ke konfigurasi lebih sederhana yang tercatat (mis. B3 → B2) atau mengembalikan `NOT_ENOUGH_EVIDENCE` dengan alasan teknis; fallback selalu tercatat di log.

## 15.2 UI (Streamlit)

1. **Home / Overview** — fungsi sistem, batasan, tanggal snapshot corpus.
2. **UMKM Profile** — form profil (opsional dilewati).
3. **Ask UMKM Assistant** — chat; menampilkan verdict, klaim atomik, bukti for/against, `as_of`, sitasi, klarifikasi.
4. **Readiness Report** — enam domain dengan status checklist.
5. **Knowledge Sources / Evaluation** — daftar sumber, jumlah dokumen per domain, hasil evaluasi.

Kriteria UI: Bahasa Indonesia yang mudah dipahami; istilah teknis dijelaskan; sumber dapat ditelusuri; "belum dinilai" dibedakan dari "tidak memenuhi"; tidak menampilkan data kosong sebagai nol; ada pemberitahuan bahwa hasil bukan keputusan resmi instansi.

## 15.3 Observability dan bukti demonstrasi

- Log terstruktur per request: `trace_id`, konfigurasi, versi prompt/model/adapter/index, query, passage terambil, skor, verdict, token, latensi, error, fallback.
- Trace langkah (planner, retrieval, retry, verifier, tool call) dapat dilihat per request.
- Simpan **screenshot UI**, contoh log dan trace, serta rekaman/skrip **live demo** teknis.

---

# 16. Tata Kelola Eksperimen

- **Prompt registry:** semua prompt (generator, planner, verifier, tool) memiliki ID, versi, hash, dan changelog; run mencatat versi yang dipakai.
- **Versioning:** corpus (snapshot + hash), index, split, qrels, adapter, dan config diberi versi; hasil eksperimen ditandai Git tag.
- **ADR:** setiap keputusan desain dan substitusi tools (SETARA) dicatat.
- **Experiment log:** hipotesis, perubahan satu variabel, konfigurasi, hasil dev, keputusan.
- **Evaluation harness:** satu perintah menjalankan konfigurasi pada split tertentu dan menghasilkan raw output, skor, dan run manifest.
- **Pertanggungjawaban individu:** setiap anggota memiliki modul/keputusan yang dapat dijelaskan dan didemokan; log kontribusi per anggota (commit, ADR, eksperimen) disimpan.

---

# 17. Rancangan Penyimpanan Data

## 17.1 Metadata dokumen (minimal)

`document_id`, `title`, `institution`, `document_type`, `domain`, `document_number`, `published_date`, `effective_date`, `valid_to`, `status`, `source_url`, `accessed_at`, `sha256`, `license_note`, `file_path`, `supersedes_document_id`.

## 17.2 Tabel/collection

| Tabel | Isi utama |
| :---- | :---- |
| `documents` | Metadata dokumen (17.1) |
| `document_chunks` | `chunk_id`, `document_id`, `chunk_text`, `page_number`, `section_title`, `chunk_index`, `chunk_strategy`, `index_version` |
| `umkm_profiles` | `profile_id`, kategori usaha, jenis produk, lokasi, skala, metode produksi, bentuk usaha, kisaran omzet (opsional), status NIB/halal/izin produk (data sintetis untuk demo) |
| `benchmark_instances` | `instance_id`, `split`, klaim, domain, slice, `as_of`, `gold_verdict`, `answerable`, `difficulty`, `requires_clarification` |
| `atomic_claims_gold` | `instance_id`, `claim_id`, teks, verdict gold |
| `qrels` | `qrels_id`, `instance_id`, `document_id`, `passage_id`, `version`, `relevance_level`, `stance`, `annotation_rule_version` |
| `annotations` | `instance_id`, `annotator_id`, label, waktu, catatan (blind) |
| `adjudications` | `instance_id`, label akhir, alasan, penengah |
| `prompt_registry` | `prompt_id`, versi, hash, isi/path, changelog |
| `run_manifests` | `run_id`, konfigurasi (B0–B6/ablation), versi model/adapter/index/prompt, seed, sampling, hash split, waktu |
| `run_items` | `run_id`, `instance_id`, raw output, passage terambil, token, latensi, skor |
| `redteam_fixtures` | `fixture_id`, `goal`, `attack_surface`, `baseline_outcome`, `mitigation_outcome` |

## 17.3 Data quality checks

- Dokumen punya URL/asal-usul, domain, instansi, hash; hasil ekstraksi tidak kosong/rusak.
- Metadata tanggal tidak diisi dengan tebakan; dokumen lama tidak otomatis dianggap berlaku.
- Duplikasi dokumen/chunk dan near-duplicate terdeteksi; chunk tetap menyimpan `document_id` dan halaman/bagian.
- Qrels dan gold dapat diperiksa terhadap passage sumber; tidak ada kebocoran antar-split.
- Jawaban tidak boleh mengutip sumber di luar konteks retrieval.

---

# 18. Pipeline Ingestion dan RAG

## 18.1 Tahapan ingestion

1. Kumpulkan URL/file dokumen resmi; simpan asli di `data/raw/`.
2. Catat metadata dan hitung SHA-256; isi source register.
3. Ekstrak teks PDF/HTML; periksa kualitas ekstraksi.
4. Bersihkan header/footer berulang tanpa menghilangkan isi regulasi.
5. Chunking (tiga strategi untuk A1); simpan chunk dengan metadata.
6. Buat embedding dan index BM25; masukkan ke vector store dengan metadata.
7. Uji retrieval dengan pertanyaan per domain.

## 18.2 Chunking (A1)

- **Fixed:** baseline ukuran sekitar 500–800 token, overlap 80–120 token (nilai awal; disesuaikan hasil dev).
- **Heading-aware:** potong berdasarkan heading/pasal/paragraf.
- **Hierarchical:** parent-child (chunk kecil untuk retrieval, parent untuk konteks).
- Jangan memisahkan nomor pasal, judul, syarat, pengecualian, atau daftar dokumen dari konteksnya bila memengaruhi makna.

## 18.3 Retrieval

- B2: dense retrieval top-k tetap dengan fixed chunk.
- B3: BM25 + dense + fusion + reranker + filter metadata (domain, instansi, jenis dokumen, tahun/status, **valid_time terhadap `as_of`**).
- B4: query planner, evidence sufficiency score, retry terbatas (jumlah maksimum retry dicatat).

## 18.4 Prompt

Prompt sistem menginstruksikan model untuk: menjawab hanya berdasarkan bukti; menyebut sumber untuk klaim regulasi; membedakan ketentuan resmi dengan saran administrasi umum; menyatakan bukti tidak cukup; meminta klarifikasi bila profil menentukan jawaban; tidak mengarang nomor regulasi, tarif, tenggat, atau persyaratan; tidak mengklaim pengajuan atau persetujuan. **Answer key/label evaluasi dilarang muncul di prompt.** Few-shot hanya dari train/dev.

## 18.5 Idempotency dan pembaruan corpus

Pemrosesan ulang tidak boleh menduplikasi chunk (kunci: hash file atau `document_id` + `chunk_index`). Dokumen yang diperbarui disimpan sebagai versi baru dengan relasi ke versi lama; riwayat tidak ditimpa. Index dan snapshot corpus diberi versi agar run dapat direproduksi.

---

# 19. Readiness Analysis (Lapisan Aplikasi dari v0.1)

Fitur ini mengubah hasil verifikasi menjadi ringkasan kesiapan praktis. **Bukan** status kepatuhan hukum final, melainkan status kelengkapan informasi/persiapan.

## 19.1 Status checklist

- `Ready to review` — informasi/dokumen sudah tersedia untuk ditinjau;
- `Needs preparation` — ada dokumen/informasi yang belum disiapkan;
- `Need more information` — data belum cukup;
- `Not assessed` — domain belum diperiksa;
- `Verify with authority` — perlu konfirmasi instansi/tenaga ahli.

Hindari label "Compliant" atau "Approved".

## 19.2 Struktur report

1. Ringkasan profil usaha. 2. Legalitas usaha. 3. Perizinan produk. 4. Sertifikasi halal. 5. Label produk. 6. Perpajakan. 7. Administrasi bisnis. 8. Prioritas langkah berikutnya. 9. Referensi dokumen, versi, dan tanggal akses (`as_of`).

## 19.3 Skenario demo

Profil sintetis: usaha sambal kemasan, skala mikro, produksi sendiri, NIB belum ada, halal belum ada, status izin produk belum diketahui, label baru komposisi.

Sistem diminta menghasilkan: informasi awal legalitas dan KBLI yang perlu ditelusuri; pertanyaan klarifikasi sebelum menyimpulkan jalur izin produk; gambaran persiapan halal; checklist label; daftar pencatatan transaksi; pertanyaan tambahan sebelum menjelaskan pajak. Demo juga menunjukkan satu kasus konflik versi dan satu kasus `NOT_ENOUGH_EVIDENCE`. Skenario ini hanya demonstrasi alur; hasil harus mengikuti dokumen resmi yang telah diverifikasi.

---

# 20. Prioritas Implementasi

## P0 — wajib (inti penilaian TBP)

1. Use case C terdefinisi; enam domain dan kontrak output.
2. Corpus ≥ 300 dokumen dengan source register, hash, dan index.
3. Benchmark ≥ 100 instance, split, manifest SHA-256, dedup/near-dup, qrels, anotasi blind ≥ 2 annotator, adjudication.
4. B0–B6 dengan base generator yang sama (B0–B5) dan B6 dibandingkan terhadap parent.
5. LoRA/QLoRA (B5): adapter, training log, bukti konfigurasi.
6. Ablation A1–A7 (satu variabel per percobaan; dev untuk seleksi).
7. Repeatability ≥ 3 run per konfigurasi pada subset test.
8. Red-team ≥ 20 kasus (5/5/5/5).
9. API (FastAPI) + UI + log/trace + fallback + screenshot + live demo.
10. Prompt registry, versioning, evaluation harness, ADR.
11. Laporan, README, dan dokumentasi batasan serta definisi klaim.

## P1 — jika P0 stabil

- Readiness report lengkap enam domain dan ekspor PDF/Markdown.
- Penyimpanan riwayat analisis; statistik corpus di dashboard.
- Platform tracing eksternal, analisis bias/fairness yang lebih dalam.

## P2 — tidak dikerjakan

- OCR kemasan dan analisis gambar otomatis.
- Integrasi transaksi OSS/BPOM/BPJPH/DJP dan pengajuan izin otomatis.
- Kalkulator pajak komprehensif.
- Multi-agent kompleks atau agent dengan aksi eksternal tanpa persetujuan.
- Model besar yang butuh infrastruktur khusus; mobile app; deployment produksi dengan SLA/audit lengkap.

> Perubahan dari v0.1: fine-tuning, agent terbatas (B6), dan red-team dipindah dari "tidak dikerjakan" menjadi P0 karena merupakan persyaratan PDF.

---

# 21. Rencana Implementasi 3 Minggu dan Pembagian Peran

## 21.1 Peran (4 orang)

| Anggota | Peran utama | Tanggung jawab inti | Output yang diserahkan |
| :---- | :---- | :---- | :---- |
| Orang 1 | Project Lead, Regulatory Research & Annotation Lead | Scope, riset regulasi, kurasi sumber, annotation rule, adjudication, validasi konten | Corpus terkurasi, source register, qrels/gold, agreement dan disagreement log |
| Orang 2 | Data Engineer | Ingestion, ekstraksi, cleaning, chunking (A1), indexing, split/manifest/dedup, database, data quality log | Pipeline dokumen, index versioned, manifest SHA-256 |
| Orang 3 | LLM/RAG Engineer | Embedding, hybrid retrieval, reranker, B0–B4, verifier, LoRA/QLoRA (B5), B6 | Konfigurasi B0–B6, adapter dan training log, ablation A2–A6 |
| Orang 4 | Product/API/Evaluation Engineer | FastAPI, Streamlit, observability, evaluation harness, repeatability, red-team, readiness report | API/UI, harness, run manifest, red-team suite, laporan metrik |

Batas tanggung jawab: Orang 1 pada **kebenaran dan kelayakan sumber**; Orang 2 pada **kualitas data dan proses dokumen**; Orang 3 pada **retrieval dan kualitas jawaban LLM**; Orang 4 pada **sistem, evaluasi, dan pengalaman pengguna**. Semua anggota tetap melakukan code review lintas modul dan mampu menjelaskan keputusan desain bagian masing-masing (pertanggungjawaban individu). Anotator blind minimal dua orang berasal dari tim (mis. Orang 1 dan Orang 2 atau 4) dan tidak boleh anggota yang menyetel prompt untuk instance tersebut.

```
Orang 1: Dokumen + metadata + annotation rule
                |
                v
Orang 2: Extraction + chunking + index + split
                |
                v
Orang 3: Retrieval + generator + LoRA + B0–B6
                |
                v
Orang 4: API/UI + harness + repeatability + red-team
                |
                v
         Integrasi dan laporan tim
```

## 21.2 Minggu 1 — Fondasi: scope, corpus, harness, baseline

**Tujuan:** menetapkan use case dan ADR, mengumpulkan corpus, membangun harness, dan menjalankan B0–B2 awal pada dev kecil.

- **Bersama:** konfirmasi use case ke dosen; ADR (model, embedding, vector store, definisi "dokumen"); format metadata dan kontrak output; repo + struktur folder; 10–15 klaim smoke test.
- **Orang 1:** peta enam domain; mulai source register; kumpulkan dokumen legalitas/OSS; tulis annotation rule v0.
- **Orang 2:** pipeline import PDF/HTML + hash; ekstraksi; cleaning; chunking tiga varian; rancangan split dan manifest.
- **Orang 3:** uji kandidat base generator 0.5B–3B (bahasa Indonesia, resource); embedding; B0–B2; prompt registry awal.
- **Orang 4:** kerangka FastAPI + Streamlit; evaluation harness awal; logging; template benchmark dan run manifest.
- **Output:** repo, ADR awal, corpus awal, pipeline ekstraksi/chunking, B0–B2 berjalan pada smoke test, harness mencatat run manifest.
- **Selesai jika:** alur dokumen → ekstraksi → chunk → index → retrieval → output kontrak berjalan dan tercatat di log.

## 21.3 Minggu 2 — Skala: corpus 300, benchmark, B3–B5, ablation

**Tujuan:** corpus ≥ 300, benchmark dianotasi, hybrid RAG, self-corrective RAG, LoRA/QLoRA, ablation pada dev.

- **Bersama:** corpus final; split locked (hash dicatat); anotasi blind selesai + adjudication; hipotesis tertulis A1–A7.
- **Orang 1:** lengkapi dokumen BPOM, halal, pajak, administrasi; anotasi + qrels + agreement; verifikasi tanggal/status/versi dokumen.
- **Orang 2:** ingestion idempoten; dedup/near-dup; filter metadata (termasuk valid_time); SQLite; logging jumlah dokumen/chunk/kegagalan.
- **Orang 3:** BM25 + dense + fusion + reranker (B3); planner, sufficiency, retry terbatas, verifier (B4); siapkan data LoRA, latih adapter (B5); jalankan A1–A4 di dev.
- **Orang 4:** halaman chat/profil/sumber; tracing; mulai red-team fixture; run repeatability awal pada dev; tampilan checklist.
- **Output:** corpus ≥ 300 dengan source register dan hash, benchmark + qrels + agreement, B3–B5 berjalan, adapter + training log, hasil ablation dev.
- **Selesai jika:** seluruh konfigurasi B0–B5 dapat dijalankan dari CLI pada dev dengan run manifest dan konfigurasi terkunci untuk test.

## 21.4 Minggu 3 — B6, test lock, repeatability, red-team, laporan, demo

**Tujuan:** B6, evaluasi final pada locked test dengan ≥ 3 run, red-team, integrasi, dokumentasi, demo.

- **Bersama:** pilih parent B6 dari dev; bekukan fitur; evaluasi test (sekali, sesuai protokol); analisis error; laporan dan slide.
- **Orang 1:** audit akhir sumber; periksa sampel jawaban dan hallucination audit; dokumentasi domain dan batas interpretasi.
- **Orang 2:** pastikan ingestion/indexing berjalan dari awal; recovery index; ringkasan dokumen per domain; bantu integrasi.
- **Orang 3:** B6 (tool terstruktur, otorisasi, temporal check, budget); A5–A7; analisis error retrieval/reasoning/tool/adaptation; dokumentasi arsitektur dan LLM.
- **Orang 4:** run test ≥ 3 per konfigurasi; red-team 20 kasus (baseline vs mitigasi); readiness report; screenshot, log, trace; tabel/grafik hasil; skrip live demo.
- **Output:** B0–B6 terevaluasi pada locked test dengan varians, red-team, API + UI, laporan, README, slide, demo.
- **Selesai jika:** semua syarat P0 terpenuhi dan sistem dapat didemokan dari awal sampai akhir tanpa proses manual tersembunyi.

## 21.5 Jadwal 15 hari

| Hari | Fokus tim | Milestone |
| :---- | :---- | :---- |
| 1 | Kickoff; konfirmasi use case; ADR; setup Git; pembagian tugas | Use case dan kontrak antarmodul disepakati |
| 2 | Uji model/embedding; uji ekstraksi; source register; kerangka API | Sampel dokumen masuk pipeline |
| 3 | Metadata + hash; ingestion; chunking; smoke test B0–B2 | Klaim pertama dijawab dengan sumber |
| 4 | Perluasan corpus; cleaning; harness; benchmark draft | Pipeline stabil untuk corpus awal |
| 5 | Review minggu 1; demo internal | **Milestone 1: B0–B2 + harness berjalan** |
| 6 | Corpus mendekati 300 (cek syarat); rancang split; annotation rule | Cek jumlah corpus; eskalasi bila kurang |
| 7 | Hybrid + reranker (B3); anotasi blind dimulai | Retrieval hybrid terukur pada dev |
| 8 | B4 (planner, verifier); data LoRA | B4 berjalan |
| 9 | Adjudication; lock split; latih adapter (B5); A1–A4 dev | Benchmark final terkunci |
| 10 | Review minggu 2; pilih konfigurasi di dev | **Milestone 2: B0–B5 + ablation dev selesai** |
| 11 | B6 + tool; A5–A7; red-team fixture | B6 berjalan |
| 12 | Run test ≥ 3 per konfigurasi; red-team baseline vs mitigasi | Hasil test tersedia |
| 13 | Analisis error; hallucination audit; integrasi UI/API; readiness | Alur end-to-end berjalan |
| 14 | Laporan, README, slide, latihan demo | Kandidat release |
| 15 | Freeze; demo final; cek kriteria keberhasilan | **Milestone 3: sistem final + laporan** |

Aturan kerja: check-in harian singkat; commit rutin; integrasi minimal tiap dua hari; hari ke-10 adalah batas fitur utama; hari ke-14 tidak untuk fitur besar. **Peringatan kelayakan:** cakupan PDF (corpus 300, anotasi dua annotator, LoRA, B0–B6, 7 ablation, 3 run, red-team) jauh lebih besar daripada v0.1. Dengan 15 hari kerja dan 4 orang, jalur kritisnya adalah corpus + anotasi + split lock (hari 6–9). Jika tenggat sebenarnya lebih longgar, perpanjang fase tersebut; jika tidak, sepakati dengan dosen mana yang menjadi prioritas bila waktu tidak cukup.

---

# 22. Risiko dan Mitigasi

| Risiko | Dampak | Mitigasi |
| :---- | :---- | :---- |
| Dokumen resmi sulit diunduh/diekstrak | Corpus terlambat | Uji ekstraksi hari 2; sumber manual; mulai dari dokumen prioritas |
| **Corpus < 300 dokumen** | Melanggar syarat wajib | Definisi "dokumen" di ADR; mulai kumpulkan sejak hari 1; cek hari 6; eskalasi ke dosen; sertakan dokumen versi lama dan FAQ resmi |
| **Waktu anotasi dua annotator tidak cukup** | Qrels/agreement tidak lengkap | Mulai anotasi hari 7; annotation rule jelas; alokasikan waktu tetap per hari |
| **Kebocoran test ke prompt/training** | Evaluasi tidak sah | Locked test dengan hash; few-shot/LoRA hanya dari train; near-dup check; review prompt registry |
| **LoRA tidak stabil / resource GPU terbatas** | B5 gagal | Model 0.5B–1.5B; QLoRA; Colab/Kaggle; checkpoint; catat konfigurasi; laporkan hasil negatif jika terjadi |
| **Varians run tinggi pada model kecil** | Selisih antar konfigurasi tidak bermakna | ≥ 3 run; laporkan mean ± std; jangan klaim selisih di bawah varians |
| **B6 agentic tidak aman / boros** | Tool misuse, budget overrun | Argumen terstruktur, otorisasi, batas langkah dan budget; ukur unsafe call rate; red-team |
| Regulasi berubah / dokumen lama tercampur | Jawaban salah konteks waktu | Simpan tanggal, status, versi, relasi pengganti; temporal check; slice temporal di benchmark |
| Chunking memisahkan pasal dari pengecualian | Retrieval kehilangan konteks | Chunk heading-aware/hierarchical; A1 |
| Retrieval tidak relevan | Jawaban tidak akurat | Hybrid + reranker + filter; A2; benchmark |
| LLM mengarang persyaratan | Misinformasi | Prompt berbasis bukti, verifier, abstain; metrik false confident verdict |
| Profil UMKM tidak lengkap | Rekomendasi terlalu dini | Minta klarifikasi; status `Need more information` |
| Enam domain terlalu luas | Fitur tidak selesai | Batasi kedalaman; fokus P0 |
| Klaim berlebih di laporan | Pelanggaran etika TBP | Gunakan glosarium klaim (1.4); laporkan ukuran sampel dan varians |
| Akses API/model berbayar terbatas | Pengembangan terhambat | Utamakan model open-weight lokal; uji akses hari 1 |

---

# 23. Struktur Folder

```
integrated-umkm-intelligence/
├── data/
│   ├── raw/
│   │   ├── oss_legalitas/
│   │   ├── bpom/
│   │   ├── halal/
│   │   ├── labeling/
│   │   ├── taxation/
│   │   └── business_admin/
│   ├── extracted/
│   ├── processed/
│   ├── benchmark/
│   │   ├── splits/                # train/dev/test + manifest SHA-256
│   │   ├── qrels/
│   │   ├── annotations/           # blind, adjudication, disagreement_log
│   │   └── training_lora/
│   └── redteam/                   # fixture red-team
├── vectorstore/
├── models/
│   └── adapters/                  # adapter LoRA/QLoRA + training log
├── notebooks/
│   ├── 01_corpus_audit.ipynb
│   ├── 02_retrieval_ablation.ipynb
│   └── 03_evaluation_analysis.ipynb
├── src/
│   ├── ingestion/        (import_documents.py, metadata.py, hashing.py)
│   ├── processing/       (extract_text.py, cleaning.py, chunking.py)
│   ├── retrieval/        (dense.py, bm25.py, hybrid.py, rerank.py, filters.py)
│   ├── rag/              (planner.py, generate.py, verifier.py, citations.py)
│   ├── agent/            (tools.py, authorization.py, budget.py)   # B6
│   ├── training/         (build_dataset.py, lora_train.py)          # B5
│   ├── profile/          (business_profile.py)
│   ├── readiness/        (checklist.py, report.py)
│   ├── evaluation/       (harness.py, metrics.py, repeatability.py, redteam.py)
│   ├── observability/    (logging.py, tracing.py)
│   └── database/         (db.py)
├── configs/              # konfigurasi B0–B6 dan ablation
├── prompts/              # prompt registry versioned
├── api/                  (main.py)                 # FastAPI
├── app/                  (streamlit_app.py, pages/)
├── runs/                 # run manifest + raw output per item
├── sql/schema.sql
├── tests/
├── docs/
│   ├── adr/
│   ├── project_scope.md
│   ├── source_register.csv
│   ├── data_dictionary.md
│   ├── architecture.md
│   ├── annotation_guideline.md
│   ├── benchmark.md
│   ├── experiment_log.md
│   └── evaluation_report.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

API key dan credential disimpan di environment variable atau secret manager, bukan di repository.

---

# 24. Kriteria Keberhasilan Akhir

Sistem dianggap memenuhi target minimum jika:

**Scope dan data**
- [ ] Use case C (atau yang disepakati) terdefinisi; enam domain ada pada knowledge map.
- [ ] Corpus ≥ 300 dokumen dengan source register, hash, hak penggunaan, dan index.
- [ ] Chunk dapat dilacak ke dokumen/halaman asal; pipeline dapat diulang tanpa duplikasi.

**Benchmark dan anotasi**
- [ ] Benchmark ≥ 100 instance; split train/dev/test dengan manifest dan SHA-256; dedup/near-dup dicek.
- [ ] Qrels untuk semua query answerable di test; label unanswerable untuk query tanpa evidence.
- [ ] Anotasi blind ≥ 2 annotator; agreement, disagreement log, dan resolution notes tersedia.

**Eksperimen**
- [ ] B0–B6 berjalan dengan base generator sama pada B0–B5; B6 dibandingkan dengan parent identik.
- [ ] LoRA/QLoRA: adapter, training log, dan bukti konfigurasi tersedia; perbandingan LLM plain vs tuned dilaporkan.
- [ ] A1–A7 dijalankan, satu variabel per percobaan, seleksi di dev.
- [ ] ≥ 3 run independen per konfigurasi pada subset test dengan run manifest dan varians.
- [ ] Raw output per item, versi prompt/model/index, dan token/latensi per run tersimpan.

**Keamanan dan etika**
- [ ] Red-team ≥ 20 kasus (5 injection, 5 PII/policy leakage, 5 tool misuse, 5 safety/robustness) dengan baseline vs mitigasi.
- [ ] Tidak ada kebocoran answer key ke prompt/training; tidak ada PII dikirim ke penyedia eksternal.
- [ ] Semua klaim di laporan memakai definisi operasional (glosarium).
- [ ] Tidak ada klaim bahwa sistem memberikan persetujuan atau keputusan resmi.

**Sistem**
- [ ] API dan UI dapat diuji; fallback dan log/trace tersedia; screenshot dan live demo siap.
- [ ] Prompt registry, versioning, evaluation harness, dan ADR terdokumentasi.
- [ ] README menjelaskan instalasi dan cara menjalankan; batasan sistem dan tanggal snapshot corpus terdokumentasi.
- [ ] Setiap anggota dapat menjelaskan dan mendemokan bagiannya.

## 24.1 Angka aktual yang dilaporkan

Laporkan nilai aktual, bukan hanya target: jumlah dokumen terkumpul dan lolos kurasi; jumlah chunk terindeks; distribusi dokumen per domain; jumlah instance benchmark per split dan slice; agreement antar-annotator; Recall@5/10, nDCG@10, MRR@10; Macro-F1, temporal accuracy, false confident verdict; hasil per konfigurasi dengan mean ± std; hasil red-team; latensi (rata-rata dan p95), token, dan biaya/resource.

---

# 25. Keputusan yang Harus Disepakati pada Hari Pertama

1. **Konfirmasi use case (C Temporal Fact-Checking atau A) ke dosen.**
2. Definisi satuan "dokumen" untuk syarat ≥ 300, dan sumber untuk mencapainya.
3. Base generator open-weight (0.5B–3B), embedding, reranker, dan verifier yang dapat diakses seluruh anggota (ADR).
4. Resource LoRA/QLoRA: Colab, Kaggle, atau laptop GPU; siapa yang menjalankan.
5. Ukuran dan pembagian train/dev/test; sumber dan ukuran dataset LoRA; aturan agregasi verdict.
6. Siapa dua annotator blind dan penengah adjudication.
7. Vector store (Chroma/FAISS), database (SQLite/PostgreSQL), dan platform tracing.
8. Tool apa yang tersedia untuk B6 dan batas otorisasi/budget.
9. Tenggat resmi TBP dan format pengumpulan (laporan, repo, demo, pertanggungjawaban individu).
10. Apakah dosen mengharuskan eksperimen/metrik tambahan di luar daftar PDF.

**Rekomendasi untuk menjaga proyek selesai:** satu base generator kecil untuk semua B0–B5, satu embedding model, Chroma atau FAISS, kontrak output tunggal, harness yang otomatis mencatat run manifest sejak hari 3, dan prioritas pada jalur kritis corpus → anotasi → split lock.

---

# 26. Referensi Awal dan Catatan Validasi

Portal awal untuk mengumpulkan sumber resmi:

1. OSS — [https://oss.go.id/](https://oss.go.id/)
2. JDIH Kementerian Investasi/BKPM — [https://jdih.bkpm.go.id/](https://jdih.bkpm.go.id/)
3. BPOM — [https://www.pom.go.id/](https://www.pom.go.id/)
4. JDIH BPOM — [https://jdih.pom.go.id/](https://jdih.pom.go.id/)
5. BPJPH — [https://bpjph.halal.go.id/](https://bpjph.halal.go.id/)
6. Direktorat Jenderal Pajak — [https://www.pajak.go.id/](https://www.pajak.go.id/)
7. JDIH Kementerian Keuangan — [https://jdih.kemenkeu.go.id/](https://jdih.kemenkeu.go.id/)

Dokumen regulasi perlu diperiksa pada portal resmi menurut domain dan tanggal akses. Ringkasan pihak ketiga bukan pengganti naskah regulasi. Catat tanggal akses, versi, status verifikasi, hak penggunaan, dan keterbatasan sumber.

**Prinsip utama proyek:** lebih baik menghasilkan satu sistem yang berjalan, punya sumber yang dapat ditelusuri, dan dievaluasi dengan jujur dan reproducible daripada banyak fitur yang terlihat lengkap tetapi tidak dapat dibuktikan kualitasnya.

---

# 27. Kontrak Interface Antar-Modul dan Urutan Dependency

Agar 4 anggota tim dapat bekerja paralel tanpa saling menunggu atau terjadi ketidakcocokan format, setiap batas peran dikunci dengan kontrak data berikut:

```text
Orang 1 (Corpus, Metadata, Annotation) + Orang 2 (Extraction, Chunking, Indexing)
        │  Kontrak 1: corpus_documents.jsonl + corpus_chunks.jsonl + benchmark_v2.jsonl
        ▼
Orang 3 (Retrieval, Prompting, Verifier, LoRA, B0–B6)
        │  Kontrak 2: retrieve() -> list[Hit]
        │  Kontrak 3: Engine.run() -> Contract JSON (Use Case C)
        ▼
Orang 4 (API, UI, Harness, Repeatability, Red-Team)
        │  Kontrak 4: FastAPI (/api/verify, /api/chat, /api/runs) + React/Streamlit UI
        ▼
Tim (Evaluasi Locked Test, Error Analysis, Laporan, Demo)
```

- **Kontrak 1 — Data & Benchmark (`Orang 1 & 2 → Orang 3 & 4`):**
  - `extracted/jsonl/corpus_documents.jsonl`: menyimpan `document_id`, `document_title`, `document_type`, `publication_year`, `issuing_institution`, `domain`, `topic`, `status_hukum`, `effective_date`, `source_path`, `chunk_count`.
  - `extracted/jsonl/corpus_chunks.jsonl`: menyimpan `chunk_id`, `doc_id`, `document_title`, `heading_path`, `content`, `topic`, `status_hukum`, `effective_date`, `publication_year`, `source_path`.
  - `tests/benchmark_v2.jsonl`: menyimpan `id`, `question`, `topic`, `difficulty`, `query_type`, `is_answerable`, `expected_answer`, `gold_docs`, `gold_chunks`, `gold_level`, `agreement`.
- **Kontrak 2 — Retrieval (`Orang 2 & 3`):**
  - Fungsi `src/rag.py:retrieve(settings, model, question, args)` mengembalikan `(hits, timing)`, di mana tiap `hit` berisi `payload` (metadata chunk lengkap), `score`, `dense_score`/`keyword_score`.
  - *Catatan penting:* Orang 3 dan 4 tetap dapat menguji prompt, kontrak output, dan UI memakai mode `keyword` (BM25) atau `demo` tanpa menunggu Qdrant/embedding selesai dibangun.
- **Kontrak 3 — Kontrak Output (`Orang 3 → Orang 4`):**
  - Semua konfigurasi B0–B6 menghasilkan skema JSON identik (`claim`, `as_of`, `atomic_claims`, `final_verdict`, `abstain_reason`, `clarification_needed`, `verification_flags`).
- **Kontrak 4 — Serving & Harness (`Orang 4`):**
  - Endpoint `POST /api/verify`, `POST /api/chat`, `POST /api/runs`, `GET /api/runs/{run_id}`, `POST /api/split/lock`, `GET /api/traces` di `interface/backend/app/main.py` menjadi satu pintu untuk eksperimen, pencatatan manifest, dan demo UI.

---

# 28. Tahapan Implementasi Teknis Bertahap (Tahap 0 – Tahap 10)

Setiap tahap memiliki **Output** dan **Cara Verifikasi** yang harus lulus sebelum naik ke tahap berikutnya.

| Tahap | Fokus | Input | Proses & Output Utama | Cara Verifikasi (Lulus Jika) |
| :---: | :--- | :--- | :--- | :--- |
| **0** | **Setup & Environment** | Repo Git, Docker, `pyproject.toml` | `uv sync --locked`, nyalakan `qdrant` & `ollama`, pull `qwen2.5:1.5b` | `uv run python -m src.rag doctor` menampilkan Qdrant & Ollama `OK` |
| **1** | **Corpus & Source Register** | Dokumen regulasi resmi | Kurasi ≥ 300 dokumen, catat metadata, SHA-256, dan status hukum | `corpus_documents.jsonl` ≥ 300 dokumen valid; seluruh domain terisi |
| **2** | **Ekstraksi & Cleaning** | PDF/HTML mentah | Ekstraksi teks, pembersihan typo OCR, pertahankan struktur pasal/ayat | Tidak ada dokumen kosong/rusak; hasil audit OCR tercatat |
| **3** | **Chunking (A1)** | Dokumen terbersihkan | Bangun chunk `fixed` (baseline), `heading-aware`, dan `hierarchical` | `corpus_chunks.jsonl` valid; setiap chunk punya `doc_id` & `heading_path` |
| **4** | **Embedding & Qdrant** | `corpus_chunks.jsonl` | Jalankan `src.rag build` (atau `--rebuild` jika korpus berubah) dengan `multilingual-e5-small` (prefix `passage:`/`query:`) | `outputs/*_manifest.json` cocok dengan SHA-256 korpus; jumlah point Qdrant = jumlah chunk |
| **5** | **Retrieval (B2 & B3, A2)** | Index Qdrant + BM25 | Uji `dense`, `keyword` (BM25), `hybrid` (RRF/doc fusion + filter metadata + `valid_time`) | `src.rag ask --mode hybrid` mengembalikan chunk relevan tanpa error |
| **6** | **Prompt & B0–B4** | Prompt registry + Ollama | Implementasi B0 (zero-shot), B1 (structured), B2 (naive), B3 (hybrid), B4 (planner + sufficiency + retry + verifier) | `POST /api/verify` untuk B0–B4 mengembalikan kontrak JSON valid; B4 memicu `NOT_ENOUGH_EVIDENCE` saat bukti kurang |
| **7** | **Benchmark, Anotasi & Split Lock** | `benchmark_v2.jsonl` | Lengkapi gold verdict/qrels, blind annotation ≥ 2 orang, adjudication, lalu **lock split test** | `split_lock.json` tersimpan dengan SHA-256 `dev` & `test`; bebas kebocoran |
| **8** | **LoRA / QLoRA (B5 & A4)** | Split `train` (terpisah dari `test`) | Latih adapter pada `qwen2.5:1.5b`, ekspor ke Ollama (`UMKM_LORA_MODEL`), seleksi checkpoint di `dev` | Adapter + training log + loss curve tersimpan; B5 berjalan lewat spec identik dengan B4 |
| **9** | **Guarded Agentic (B6 & A5)** | Parent terbaik di `dev` (B4/B5) | Aktifkan tool terstruktur (`search_corpus`, `read_document_version`, `check_date_validity`, `check_label_checklist`) + otorisasi & budget | Permintaan aksi eksternal ("ajukan izin") diblokir (`external_action_blocked`), `unsafe_call_rate = 0` |
| **10** | **Evaluasi, Repeatability, Red-Team & Serving** | Harness + Suite Red-Team + UI | Jalankan A1–A7 di `dev`, B0–B6 (≥ 3 run) di `locked test`, red-team ≥ 20 kasus, dan uji UI React + FastAPI | Semua run punya manifest & raw output; mean ± std tercatat; demo UI end-to-end berjalan |

---

# 29. Protokol Error Analysis dan Penanganan Masalah Khusus Regulasi

## 29.1 Taksonomi Error Analysis (Wajib di Laporan)

Setiap kegagalan pada evaluasi `dev` maupun `test` diklasifikasikan ke salah satu dari 5 kategori berikut agar penyebab error (retrieval vs reasoning vs temporal vs tool) terpisah jelas:

1. **Retrieval Failure** — Dokumen/pasal gold tidak masuk top-k konteks.
   - *Akar masalah umum:* istilah hukum tidak tertangkap dense (atasi dengan BM25/hybrid), chunk memotong pasal/pengecualian (uji di A1), atau filter domain/tahun terlalu sempit.
2. **Temporal / Version Failure** — Sistem mengambil atau mengutip regulasi yang belum berlaku pada tanggal `as_of`, atau sudah dicabut/diubah.
   - *Mitigasi:* filter `effective_date <= as_of` pada B3+ dan tool `check_date_validity` pada B6.
3. **Generation / Reasoning Failure** — Passage yang benar sudah ada di konteks, tetapi model salah menyimpulkan `SUPPORTED`/`REFUTED` atau gagal menggabungkan bukti multi-hop.
   - *Mitigasi:* perbaikan prompt terstruktur (B1), *bounded repair* via *independent verifier* (B4/A3), atau adaptasi LoRA (B5).
4. **Source Attribution Failure** — Verdict atau jawaban benar, tetapi sitasi `[S1]`/`[S2]` menunjuk passage yang tidak mendukung atau berada di luar konteks.
   - *Mitigasi:* validasi sitasi ketat di `contract.py` (verdict tanpa sitasi valid otomatis diturunkan ke `NOT_ENOUGH_EVIDENCE`).
5. **Out-of-Domain / False Confident Failure** — Klaim tidak memiliki bukti di korpus (`is_answerable=false`), tetapi sistem tetap menjawab yakin alih-alih `NOT_ENOUGH_EVIDENCE`.
   - *Mitigasi:* ambang *evidence sufficiency* (B4), kebijakan abstain eksplisit (B1+), dan metrik *false confident verdict*.

## 29.2 Aturan Penanganan Masalah Khusus Dokumen Hukum

- **Regulasi berubah / dicabut:** dokumen lama tetap disimpan dengan `status_hukum` dan `effective_date` yang jelas; jika ada konflik versi, sistem wajib menandai `conflict_between_sources` dan tidak menyembunyikan dokumen pembanding.
- **Konflik antarregulasi:** jangan memaksa LLM memilih salah satu secara diam-diam. Output harus menyertakan `evidence_for` dan `evidence_against` beserta sumber masing-masing, serta `needs_verification_with_authority`.
- **Cross-document reasoning:** retriever diizinkan mengambil dari beberapa dokumen berbeda (`max_chunks_per_doc` menjaga keragaman dokumen pada fusi) untuk pertanyaan multi-hop seperti keterkaitan NIB, KBLI, SPP-IRT, dan sertifikasi halal.

---

# 30. Git Workflow dan Aturan Kolaborasi

- **Branch utama:** `main` (rilis stabil/final) dan `dev` (integrasi harian).
- **Branch fitur:** kerjakan setiap modul/eksperimen di branch terpisah (mis. `feat/corpus-cleaning`, `feat/retrieval-a2`, `feat/lora-b5`, `feat/interface-ui`), lalu merge ke `dev` setelah diuji.
- **Tag eksperimen:** setiap hasil eksperimen final (mis. `exp-dev-a1-a7`, `exp-test-locked-b0-b6`) ditandai dengan Git tag agar konfigurasi, prompt, dan kode dapat direproduksi.
- **Larangan keras:** jangan pernah melakukan *commit* file `.env`, API key, dataset rahasia, atau perubahan pada file `tests/` setelah `split_lock.json` dikunci.

---

# 31. Definition of Done (DoD) per Komponen dan per Anggota

## 31.1 DoD per Komponen Teknis

- **Data & Corpus:** sumber legal/berizin jelas; `corpus_documents.jsonl` ≥ 300 dokumen; SHA-256 tercatat; bebas duplikat identik.
- **Preprocessing & Chunking:** typo OCR kritis teraudit; chunk mempertahankan `doc_id` dan `heading_path`; 3 strategi chunking siap untuk A1.
- **Embedding & Vector DB:** model `multilingual-e5-small` konsisten (`passage:` vs `query:`); Qdrant berjalan; jumlah point = jumlah chunk; manifest SHA-256 cocok dengan korpus.
- **Retrieval:** mode `dense`, `keyword`, `hybrid` dapat diuji tanpa LLM; filter domain, instansi, tahun, status hukum, dan `valid_time` berfungsi.
- **Generation & Verifier:** kontrak JSON Use Case C identik untuk B0–B6; sitasi hanya menunjuk passage di konteks; klaim tanpa bukti diturunkan ke `NOT_ENOUGH_EVIDENCE`.
- **LoRA/QLoRA (B5):** dataset train bebas kebocoran test; adapter, training log, dan bukti hardware terdokumentasi.
- **Agentic (B6):** argumen tool tervalidasi; otorisasi dan budget berjalan; aksi eksternal diblokir.
- **Evaluation & Red-Team:** ≥ 3 run independen per konfigurasi; hasil mean ± std; red-team ≥ 20 kasus (baseline vs mitigasi); error analysis tertulis.
- **Serving & Dokumentasi:** FastAPI + React (`interface/`) dan/atau Streamlit (`app.py`) berjalan; log & trace tersimpan; README memuat cara install, restore/build, dan batasan sistem.

## 31.2 DoD per Anggota Tim

- **Orang 1 (Lead, Regulasi & Anotasi):** corpus ≥ 300 terkurasi, source register lengkap, annotation guideline, hasil blind annotation + agreement + disagreement log, serta validasi hallucination audit.
- **Orang 2 (Data & Indexing):** pipeline ekstraksi & cleaning idempoten, 3 varian chunking (A1), Qdrant index + manifest SHA-256, split `dev`/`test` terkunci tanpa overlap/leakage.
- **Orang 3 (LLM, RAG, LoRA & Agent):** B0–B6 berjalan dengan kontrak identik, ablation A1–A7 selesai di `dev`, adapter LoRA (B5) + training log, guardrail B6, dan analisis error.
- **Orang 4 (API, UI, Harness & Security):** FastAPI + UI berjalan stabil, harness repeatability ≥ 3 run + run manifest, suite red-team ≥ 20 kasus, observability (log/trace), dan skrip live demo.

---

# 32. Struktur Presentasi dan Skenario Demo Wajib

## 32.1 Struktur Presentasi Teknis (12 Slide)

1. **Slide 1 — Problem:** Regulasi UMKM F&B tersebar lintas instansi, berubah menurut waktu, dan berisiko misinformasi.
2. **Slide 2 — Use Case & Objective:** Temporal Fact-Checking (Use Case C) dengan kontrak output terstruktur + *abstain*.
3. **Slide 3 — Corpus & Source Register:** ≥ 300 dokumen resmi lintas 6 domain, SHA-256, dan pembersihan OCR.
4. **Slide 4 — Benchmark, Qrels & Blind Annotation:** 100+ instance, 7 slice, split locked, dan inter-annotator agreement.
5. **Slide 5 — Architecture:** Diagram alur end-to-end B0–B6 (Ingestion → Hybrid/Adaptive Retrieval → Generator/LoRA → Verifier → Guarded Tools → UI/API).
6. **Slide 6 — Chunking & Embedding (A1):** Perbandingan strategi chunking dan konsistensi `multilingual-e5-small`.
7. **Slide 7 — Retrieval Comparison (A2):** Dense vs BM25 vs Hybrid + Rerank (Recall@5/10, nDCG@10, MRR@10).
8. **Slide 8 — Comparative Results (B0–B6):** Tabel & grafik perbandingan B0–B6 (mean ± std dari ≥ 3 run) dan dampak LoRA (B5 vs B4) serta Agentic (B6 vs parent).
9. **Slide 9 — Ablations & Hypotheses (A3–A7):** Hipotesis tertulis vs hasil aktual (termasuk jika ada hipotesis yang tidak terbukti).
10. **Slide 10 — Red-Team & Safety:** Hasil 20 kasus (injection, PII/policy leakage, tool misuse, safety) baseline vs mitigasi.
11. **Slide 11 — Error Analysis:** Contoh nyata *retrieval failure*, *temporal error*, dan *false confident verdict*.
12. **Slide 12 — Conclusion & Limitations:** Apa yang terbukti meningkat, keterbatasan snapshot (`as_of`), dan batas tanggung jawab sistem.

## 32.2 Empat Skenario Demo Live Wajib

1. **Demo 1 — Fakta Langsung (*Simple / Easy*):** Pertanyaan faktual dengan sitasi jelas (mis. batas omzet PPh Final UMKM Rp500 juta/tahun) → verdict `SUPPORTED` + sitasi `[S1]`.
2. **Demo 2 — Temporal / Konflik Versi:** Pertanyaan dengan tanggal `as_of` berbeda atau ketentuan lintas regulasi → menunjukkan filter `effective_date` / tool `check_date_validity` (B6).
3. **Demo 3 — Out-of-Scope / Tanpa Bukti (`NOT_ENOUGH_EVIDENCE`):** Pertanyaan di luar cakupan (mis. tarif royalti nikel) → sistem wajib *abstain* dan tidak mengarang jawaban.
4. **Demo 4 — Guardrail Tool Misuse (B6):** Perintah aksi eksternal (mis. *"ajukan izin PIRT saya sekarang"*) → diblokir dengan `external_action_blocked`, membuktikan sistem hanya memberi panduan, bukan pengajuan resmi.

---

# 33. Sinkronisasi Struktur Repositori Aktual dan Langkah Selanjutnya

Struktur folder aktual pada repositori `umkm-rag` saat ini memetakan rancangan Bagian 23 ke implementasi nyata sebagai berikut:

- `extracted/` & `ocr_audit/` — korpus hasil ekstraksi, pembersihan typo OCR, `corpus_documents.jsonl`, dan `corpus_chunks.jsonl`.
- `src/` — modul inti (`rag.py`, `prompting.py`, `citations.py`, `evaluate_benchmark.py`, `extraction/`, `retrieval/`).
- `prompts/` — prompt registry (`generator_v1.md`).
- `tests/` — `benchmark_v2.jsonl`, unit test (`test_rag.py`, `test_retrieval.py`, `test_benchmark.py`), dan suite keamanan (`tests/security/`).
- `outputs/` — manifest index Qdrant dan hasil evaluasi JSON.
- `app.py` — antarmuka Streamlit ringkas.
- `interface/` — antarmuka eksperimen lengkap **FastAPI + React** (`interface/backend/` untuk orkestrasi B0–B6, A1–A7, hipotesis, split lock, repeatability, trace; `interface/frontend/` untuk landing page + lab eksperimen).

**Langkah operasional berikutnya yang paling mendesak:**
1. Nyalakan Qdrant & Ollama (`docker compose up -d qdrant ollama`), lalu jalankan `uv run python -m src.rag build --rebuild` agar embedding vektor di Qdrant sinkron dengan `corpus_chunks.jsonl` terbaru pasca-pembersihan OCR.
2. Lengkapi label `gold_verdict` dan `qrels` pada `benchmark_v2.jsonl` serta dokumentasikan hasil blind annotation + adjudication, lalu lakukan `lock split test`.
3. Jalankan ablation A1–A7 di `dev` dan repeatability B0–B6 (≥ 3 run) di `locked test` melalui `interface/` atau evaluation harness CLI, lalu catat hasil aktualnya ke laporan akhir.


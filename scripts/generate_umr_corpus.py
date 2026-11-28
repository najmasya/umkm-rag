import os
import sys

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from src.extraction.umr_pdf_builder import create_legal_pdf

def build_all_umr_documents():
    base_target = "corpus/dokumen ketenagakerjaan/pengupahan"
    
    docs_to_generate = [
        # 1. JAWA TIMUR UMK
        {
            "path": f"{base_target}/jawa_timur/kepgub_jatim_802_2025_umk.pdf",
            "kop": "GUBERNUR JAWA TIMUR\nKEPUTUSAN GUBERNUR JAWA TIMUR",
            "number": "NOMOR 188/802/KPTS/013/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI PROVINSI JAWA TIMUR TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan perlindungan upah pekerja/buruh guna menjaga kelangsungan usaha dan peningkatan kesejahteraan;"),
                ("b", "bahwa berdasarkan rekomendasi Bupati/Walikota se-Jawa Timur serta saran pertimbangan Dewan Pengupahan Provinsi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Penetapan Perppu Cipta Kerja menjadi UU;"),
                ("3", "Peraturan Pemerintah Nomor 36 Tahun 2021 tentang Pengupahan jo. PP Nomor 51 Tahun 2023.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Jawa Timur Tahun 2025 sebagaimana tercantum dalam Lampiran yang merupakan bagian tidak terpisahkan dari Keputusan ini.",
                "KEDUA": "Upah Minimum Kabupaten/Kota berlaku bagi pekerja/buruh dengan masa kerja kurang dari 1 (satu) tahun pada perusahaan yang bersangkutan.",
                "KETIGA": "Pengusaha dilarang membayar upah lebih rendah dari ketentuan Upah Minimum Kabupaten/Kota sebagaimana dimaksud dalam Diktum KESATU.",
                "KEEMPAT": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR JAWA TIMUR NOMOR 188/802/KPTS/013/2024\nDAFTAR BESARAN UPAH MINIMUM KABUPATEN/KOTA DI PROVINSI JAWA TIMUR TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Surabaya", "Rp4.725.479,00"],
                    ["2", "Kabupaten Gresik", "Rp4.642.031,00"],
                    ["3", "Kabupaten Sidoarjo", "Rp4.638.582,00"],
                    ["4", "Kabupaten Pasuruan", "Rp4.635.133,00"],
                    ["5", "Kabupaten Mojokerto", "Rp4.624.787,00"],
                    ["6", "Kabupaten Malang", "Rp3.368.275,00"],
                    ["7", "Kota Malang", "Rp3.309.144,00"],
                    ["8", "Kota Batu", "Rp3.155.367,00"],
                    ["9", "Kota Pasuruan", "Rp3.138.838,00"],
                    ["10", "Kabupaten Jombang", "Rp2.945.544,00"],
                    ["11", "Kabupaten Tuban", "Rp2.864.225,00"],
                    ["12", "Kota Mojokerto", "Rp2.847.000,00"],
                    ["13", "Kabupaten Lamongan", "Rp2.828.323,00"],
                    ["14", "Kabupaten Probolinggo", "Rp2.801.340,00"],
                    ["15", "Kota Probolinggo", "Rp2.701.086,00"],
                    ["16", "Kabupaten Jember", "Rp2.665.262,00"],
                    ["17", "Kabupaten Banyuwangi", "Rp2.638.628,00"],
                    ["18", "Kota Kediri", "Rp2.415.494,00"],
                    ["19", "Kabupaten Bojonegoro", "Rp2.371.016,00"],
                    ["20", "Kabupaten Kediri", "Rp2.340.758,00"],
                    ["21", "Kota Blitar", "Rp2.330.000,00"],
                    ["22", "Kabupaten Tulungagung", "Rp2.300.000,00"],
                    ["23", "Kabupaten Lumajang", "Rp2.281.469,00"],
                    ["24", "Kota Madiun", "Rp2.274.277,00"],
                    ["25", "Kabupaten Nganjuk", "Rp2.258.455,00"],
                    ["26", "Kabupaten Blitar", "Rp2.256.050,00"],
                    ["27", "Kabupaten Sumenep", "Rp2.249.113,00"],
                    ["28", "Kabupaten Madiun", "Rp2.243.291,00"],
                    ["29", "Kabupaten Ngawi", "Rp2.241.054,00"],
                    ["30", "Kabupaten Bangkalan", "Rp2.240.775,00"],
                    ["31", "Kabupaten Magetan", "Rp2.238.808,00"],
                    ["32", "Kabupaten Ponorogo", "Rp2.235.311,00"],
                    ["33", "Kabupaten Pamekasan", "Rp2.229.773,00"],
                    ["34", "Kabupaten Trenggalek", "Rp2.223.163,00"],
                    ["35", "Kabupaten Pacitan", "Rp2.199.337,00"],
                    ["36", "Kabupaten Bondowoso", "Rp2.183.590,00"],
                    ["37", "Kabupaten Situbondo", "Rp2.172.612,00"],
                    ["38", "Kabupaten Sampang", "Rp2.172.612,00"]
                ]
            }
        },
        # 2. BALI UMP
        {
            "path": f"{base_target}/bali/kepgub_bali_979_2025_ump.pdf",
            "kop": "GUBERNUR BALI\nKEPUTUSAN GUBERNUR BALI",
            "number": "NOMOR 979/01-A/HK/2024 TENTANG UPAH MINIMUM PROVINSI BALI TAHUN 2025",
            "menimbang": [
                ("a", "bahwa dalam rangka memelihara daya beli pekerja/buruh dan mendorong produktivitas daerah Provinsi Bali;"),
                ("b", "bahwa berdasarkan hasil sidang Dewan Pengupahan Daerah Provinsi Bali telah direkomendasikan penyesuaian UMP.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Penetapan Perppu Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Bali Tahun 2025 sebesar Rp2.813.672,00 (dua juta delapan ratus tiga belas ribu enam ratus tujuh puluh dua rupiah) per bulan.",
                "KEDUA": "Upah Minimum Provinsi Bali berlaku bagi pekerja/buruh dengan masa kerja kurang dari 1 (satu) tahun.",
                "KETIGA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Provinsi.",
                "KEEMPAT": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            }
        },
        # 3. BALI UMK
        {
            "path": f"{base_target}/bali/kepgub_bali_980_2025_umk.pdf",
            "kop": "GUBERNUR BALI\nKEPUTUSAN GUBERNUR BALI",
            "number": "NOMOR 980/01-A/HK/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI PROVINSI BALI TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin kepastian berusaha dan perlindungan pekerja pada kabupaten/kota di Provinsi Bali;"),
                ("b", "bahwa Bupati dan Walikota se-Bali telah menyampaikan rekomendasi besaran Upah Minimum Kabupaten/Kota.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Perubahan atas PP 36/2021 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Bali Tahun 2025 sebagaimana tercantum dalam Lampiran.",
                "KEDUA": "Kabupaten yang belum memiliki Dewan Pengupahan dan tidak menetapkan UMK menggunakan Upah Minimum Provinsi.",
                "KETIGA": "Upah Minimum Kabupaten/Kota mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR BALI NOMOR 980/01-A/HK/2024\nDAFTAR UPAH MINIMUM KABUPATEN/KOTA DI BALI TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Badung", "Rp3.318.628,00"],
                    ["2", "Kota Denpasar", "Rp3.096.823,00"],
                    ["3", "Kabupaten Gianyar", "Rp2.928.713,00"],
                    ["4", "Kabupaten Tabanan", "Rp2.913.947,00"],
                    ["5", "Kabupaten Klungkung", "Rp2.813.672,00"],
                    ["6", "Kabupaten Karangasem", "Rp2.813.672,00"],
                    ["7", "Kabupaten Buleleng", "Rp2.813.672,00"],
                    ["8", "Kabupaten Jembrana", "Rp2.813.672,00"],
                    ["9", "Kabupaten Bangli", "Rp2.813.672,00"]
                ]
            }
        },
        # 4. SUMATERA UTARA UMP
        {
            "path": f"{base_target}/sumatera_utara/kepgub_sumut_188_2025_ump.pdf",
            "kop": "GUBERNUR SUMATERA UTARA\nKEPUTUSAN GUBERNUR SUMATERA UTARA",
            "number": "NOMOR 188.44/991/KPTS/2024 TENTANG PENETAPAN UPAH MINIMUM PROVINSI SUMATERA UTARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga stabilitas daya beli pekerja dan iklim ketenagakerjaan di Sumatera Utara;"),
                ("b", "bahwa penetapan UMP dihitung berdasarkan formula Peraturan Pemerintah Nomor 51 Tahun 2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 36 Tahun 2021 jo PP Nomor 51 Tahun 2023.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Sumatera Utara Tahun 2025 sebesar Rp2.809.915,00 (dua juta delapan ratus sembilan ribu sembilan ratus lima belas rupiah) per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja yang mempunyai masa kerja kurang dari satu tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 5. SUMATERA UTARA UMK
        {
            "path": f"{base_target}/sumatera_utara/kepgub_sumut_189_2025_umk.pdf",
            "kop": "GUBERNUR SUMATERA UTARA\nKEPUTUSAN GUBERNUR SUMATERA UTARA",
            "number": "NOMOR 188.44/998/KPTS/2024 TENTANG PENETAPAN UPAH MINIMUM KABUPATEN/KOTA DI SUMATERA UTARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menetapkan standar upah pada masing-masing Kabupaten/Kota di wilayah Sumatera Utara;"),
                ("b", "bahwa telah diterima rekomendasi besaran UMK dari masing-masing kepala daerah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Sumatera Utara Tahun 2025 sebagaimana tercantum dalam Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SUMATERA UTARA\nBESARAN UPAH MINIMUM KABUPATEN/KOTA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Medan", "Rp3.769.082,00"],
                    ["2", "Kabupaten Deli Serdang", "Rp3.505.076,00"],
                    ["3", "Kabupaten Karo", "Rp3.358.951,00"],
                    ["4", "Kabupaten Batu Bara", "Rp3.451.671,00"],
                    ["5", "Kabupaten Labuhanbatu", "Rp3.228.339,00"],
                    ["6", "Kabupaten Labuhanbatu Utara", "Rp3.245.545,00"],
                    ["7", "Kabupaten Labuhanbatu Selatan", "Rp3.348.650,00"],
                    ["8", "Kabupaten Serdang Bedagai", "Rp3.111.000,00"],
                    ["9", "Kabupaten Tapanuli Selatan", "Rp3.090.695,00"],
                    ["10", "Kabupaten Tapanuli Tengah", "Rp3.085.000,00"],
                    ["11", "Kabupaten Asahan", "Rp3.064.084,00"],
                    ["12", "Kabupaten Toba", "Rp2.959.021,00"],
                    ["13", "Kabupaten Mandailing Natal", "Rp2.911.736,00"],
                    ["14", "Kabupaten Simalungun", "Rp2.896.120,00"],
                    ["15", "Kota Binjai", "Rp2.887.667,00"],
                    ["16", "Kabupaten Tapanuli Utara", "Rp2.833.432,00"],
                    ["17", "Kota Tebing Tinggi", "Rp2.822.726,00"],
                    ["18", "Kota Pematangsiantar", "Rp2.820.000,00"],
                    ["19", "Kabupaten Langkat", "Rp2.809.915,00"],
                    ["20", "Kabupaten Dairi", "Rp2.809.915,00"]
                ]
            }
        },
        # 6. RIAU UMP
        {
            "path": f"{base_target}/riau/kepgub_riau_1688_2025_ump.pdf",
            "kop": "GUBERNUR RIAU\nKEPUTUSAN GUBERNUR RIAU",
            "number": "NOMOR Kpts.1688/XI/2024 TENTANG UPAH MINIMUM PROVINSI RIAU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk mewujudkan penghasilan yang layak bagi pekerja/buruh di Provinsi Riau;"),
                ("b", "bahwa penghitungan penyesuaian nilai UMP telah sesuai formula dalam PP No. 51 Tahun 2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 36 Tahun 2021 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Riau Tahun 2025 sebesar Rp3.294.625,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja/buruh berstatus masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 7. RIAU UMK
        {
            "path": f"{base_target}/riau/kepgub_riau_1689_2025_umk.pdf",
            "kop": "GUBERNUR RIAU\nKEPUTUSAN GUBERNUR RIAU",
            "number": "NOMOR Kpts.1689/XI/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI RIAU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin kepastian upah bagi pekerja di kabupaten dan kota se-Provinsi Riau;"),
                ("b", "bahwa seluruh Bupati dan Walikota telah mengusulkan besaran UMK.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Provinsi Riau Tahun 2025 sebagaimana termuat dalam Lampiran.",
                "KEDUA": "Pengusaha dilarang mengurangi upah yang sudah ada jika nilainya di atas UMK.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR RIAU\nBESARAN UPAH MINIMUM KABUPATEN/KOTA DI RIAU TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Dumai", "Rp3.867.295,00"],
                    ["2", "Kabupaten Bengkalis", "Rp3.693.540,00"],
                    ["3", "Kabupaten Kuantan Singingi", "Rp3.467.414,00"],
                    ["4", "Kabupaten Siak", "Rp3.465.900,00"],
                    ["5", "Kota Pekanbaru", "Rp3.451.584,00"],
                    ["6", "Kabupaten Pelalawan", "Rp3.395.000,00"],
                    ["7", "Kabupaten Indragiri Hulu", "Rp3.364.500,00"],
                    ["8", "Kabupaten Rokan Hulu", "Rp3.360.000,00"],
                    ["9", "Kabupaten Rokan Hilir", "Rp3.332.000,00"],
                    ["10", "Kabupaten Kampar", "Rp3.300.258,00"],
                    ["11", "Kabupaten Kepulauan Meranti", "Rp3.294.625,00"],
                    ["12", "Kabupaten Indragiri Hilir", "Rp3.294.625,00"]
                ]
            }
        },
        # 8. KEPULAUAN RIAU UMP
        {
            "path": f"{base_target}/kepulauan_riau/kepgub_kepri_1312_2025_ump.pdf",
            "kop": "GUBERNUR KEPULAUAN RIAU\nKEPUTUSAN GUBERNUR KEPULAUAN RIAU",
            "number": "NOMOR 1312 TAHUN 2024 TENTANG UPAH MINIMUM PROVINSI KEPULAUAN RIAU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga kestabilan ekonomi ketenagakerjaan daerah perbatasan maritim Kepri;"),
                ("b", "bahwa Dewan Pengupahan Provinsi Kepulauan Riau telah menyampaikan usulan besaran UMP.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Kepulauan Riau Tahun 2025 sebesar Rp3.402.492,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja berstatus masa kerja di bawah satu tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 9. KEPULAUAN RIAU UMK
        {
            "path": f"{base_target}/kepulauan_riau/kepgub_kepri_1313_2025_umk.pdf",
            "kop": "GUBERNUR KEPULAUAN RIAU\nKEPUTUSAN GUBERNUR KEPULAUAN RIAU",
            "number": "NOMOR 1313 TAHUN 2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI KEPULAUAN RIAU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk mendorong investasi industri kawasan FTZ dan perlindungan tenaga kerja lokal;"),
                ("b", "bahwa rekomendasi Kepala Daerah Kabupaten dan Kota se-Kepri telah disetujui.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Kepulauan Riau Tahun 2025 sebagaimana termuat dalam Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari UMK yang telah ditetapkan.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR KEPULAUAN RIAU\nDAFTAR UPAH MINIMUM KABUPATEN/KOTA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Batam", "Rp4.685.050,00"],
                    ["2", "Kabupaten Bintan", "Rp3.950.950,00"],
                    ["3", "Kabupaten Kepulauan Anambas", "Rp3.835.000,00"],
                    ["4", "Kabupaten Karimun", "Rp3.715.000,00"],
                    ["5", "Kota Tanjungpinang", "Rp3.402.492,00"],
                    ["6", "Kabupaten Natuna", "Rp3.402.492,00"],
                    ["7", "Kabupaten Lingga", "Rp3.402.492,00"]
                ]
            }
        },
        # 10. KALIMANTAN TIMUR UMK
        {
            "path": f"{base_target}/kalimantan_timur/kepgub_kaltim_482_2025_umk.pdf",
            "kop": "GUBERNUR KALIMANTAN TIMUR\nKEPUTUSAN GUBERNUR KALIMANTAN TIMUR",
            "number": "NOMOR 561/K.482/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI KALIMANTAN TIMUR TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menyesuaikan upah pekerja seiring pertumbuhan ekonomi kawasan IKN Nusantara dan Kaltim;"),
                ("b", "bahwa usulan Bupati dan Walikota se-Kaltim telah diverifikasi oleh Dewan Pengupahan.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Provinsi Kalimantan Timur Tahun 2025 sebagaimana dalam Lampiran.",
                "KEDUA": "Upah Minimum Kabupaten/Kota berlaku bagi pekerja dengan masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR KALIMANTAN TIMUR\nDAFTAR UMK DI KALIMANTAN TIMUR TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Berau", "Rp3.832.297,00"],
                    ["2", "Kabupaten Penajam Paser Utara", "Rp3.715.817,00"],
                    ["3", "Kabupaten Kutai Barat", "Rp3.711.017,00"],
                    ["4", "Kabupaten Mahakam Ulu", "Rp3.711.017,00"],
                    ["5", "Kota Bontang", "Rp3.549.307,00"],
                    ["6", "Kabupaten Kutai Kartanegara", "Rp3.536.506,00"],
                    ["7", "Kabupaten Kutai Timur", "Rp3.515.000,00"],
                    ["8", "Kota Samarinda", "Rp3.497.124,00"],
                    ["9", "Kota Balikpapan", "Rp3.475.595,00"],
                    ["10", "Kabupaten Paser", "Rp3.372.362,00"]
                ]
            }
        },
        # 11. KALIMANTAN BARAT UMP
        {
            "path": f"{base_target}/kalimantan_barat/kepgub_kalbar_1289_2025_ump.pdf",
            "kop": "GUBERNUR KALIMANTAN BARAT\nKEPUTUSAN GUBERNUR KALIMANTAN BARAT",
            "number": "NOMOR 1289/DISNAKERTRAN/2024 TENTANG UPAH MINIMUM PROVINSI KALIMANTAN BARAT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memelihara kesejahteraan pekerja dan menjaga kelangsungan dunia usaha di Kalbar;"),
                ("b", "bahwa perhitungan UMP telah mengacu formula dalam PP No 51 Tahun 2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 36 Tahun 2021 jo PP Nomor 51 Tahun 2023.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Kalimantan Barat Tahun 2025 sebesar Rp2.702.616,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja dengan masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku mulai tanggal 1 Januari 2025."
            }
        },
        # 12. KALIMANTAN BARAT UMK
        {
            "path": f"{base_target}/kalimantan_barat/kepgub_kalbar_1290_2025_umk.pdf",
            "kop": "GUBERNUR KALIMANTAN BARAT\nKEPUTUSAN GUBERNUR KALIMANTAN BARAT",
            "number": "NOMOR 1290/DISNAKERTRAN/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI KALBAR TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan pedoman pengupahan di tingkat kabupaten dan kota di Provinsi Kalimantan Barat;"),
                ("b", "bahwa usulan Bupati dan Walikota telah dievaluasi Dewan Pengupahan Provinsi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Kalimantan Barat Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Perusahaan dilarang membayar upah lebih rendah dari ketetapan UMK.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR KALBAR\nDAFTAR BESARAN UMK DI KALIMANTAN BARAT TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Ketapang", "Rp3.188.986,00"],
                    ["2", "Kabupaten Kayong Utara", "Rp3.024.184,00"],
                    ["3", "Kabupaten Sambas", "Rp2.890.000,00"],
                    ["4", "Kota Singkawang", "Rp2.885.900,00"],
                    ["5", "Kabupaten Sanggau", "Rp2.880.000,00"],
                    ["6", "Kabupaten Bengkayang", "Rp2.870.000,00"],
                    ["7", "Kabupaten Landak", "Rp2.868.000,00"],
                    ["8", "Kabupaten Sintang", "Rp2.850.000,00"],
                    ["9", "Kota Pontianak", "Rp2.840.206,00"],
                    ["10", "Kabupaten Sekadau", "Rp2.780.000,00"],
                    ["11", "Kabupaten Melawi", "Rp2.775.000,00"],
                    ["12", "Kabupaten Kapuas Hulu", "Rp2.748.000,00"],
                    ["13", "Kabupaten Kubu Raya", "Rp2.702.616,00"],
                    ["14", "Kabupaten Mempawah", "Rp2.702.616,00"]
                ]
            }
        },
        # 13. KALIMANTAN SELATAN UMP
        {
            "path": f"{base_target}/kalimantan_selatan/kepgub_kalsel_100_2025_ump.pdf",
            "kop": "GUBERNUR KALIMANTAN SELATAN\nKEPUTUSAN GUBERNUR KALIMANTAN SELATAN",
            "number": "NOMOR 100.3.3.1/0972/KUM/2024 TENTANG UPAH MINIMUM PROVINSI KALIMANTAN SELATAN TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga stabilitas daya beli pekerja dan meningkatkan iklim investasi di Kalsel;"),
                ("b", "bahwa perhitungan UMP berdasar pada ketentuan perundang-undangan pengupahan.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Kalimantan Selatan Tahun 2025 sebesar Rp3.282.812,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja berstatus masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 14. KALIMANTAN SELATAN UMK
        {
            "path": f"{base_target}/kalimantan_selatan/kepgub_kalsel_101_2025_umk.pdf",
            "kop": "GUBERNUR KALIMANTAN SELATAN\nKEPUTUSAN GUBERNUR KALIMANTAN SELATAN",
            "number": "NOMOR 100.3.3.1/0979/KUM/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI KALSEL TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memenuhi hak pekerja atas penghasilan layak di kabupaten/kota di Kalimantan Selatan;"),
                ("b", "bahwa usulan Bupati dan Walikota telah diverifikasi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Kalimantan Selatan Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Bagi daerah yang tidak mengusulkan UMK berlaku UMP Kalimantan Selatan.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR KALSEL\nBESARAN UPAH MINIMUM KABUPATEN/KOTA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Kotabaru", "Rp3.420.705,00"],
                    ["2", "Kota Banjarmasin", "Rp3.377.978,00"],
                    ["3", "Kabupaten Tabalong", "Rp3.372.955,00"],
                    ["4", "Kabupaten Tanah Bumbu", "Rp3.286.000,00"],
                    ["5", "Kota Banjarbaru", "Rp3.282.812,00"],
                    ["6", "Kabupaten Banjar", "Rp3.282.812,00"],
                    ["7", "Kabupaten Barito Kuala", "Rp3.282.812,00"],
                    ["8", "Kabupaten Tapin", "Rp3.282.812,00"],
                    ["9", "Kabupaten Hulu Sungai Selatan", "Rp3.282.812,00"],
                    ["10", "Kabupaten Hulu Sungai Tengah", "Rp3.282.812,00"],
                    ["11", "Kabupaten Hulu Sungai Utara", "Rp3.282.812,00"],
                    ["12", "Kabupaten Balangan", "Rp3.282.812,00"],
                    ["13", "Kabupaten Tanah Laut", "Rp3.282.812,00"]
                ]
            }
        },
        # 15. SULAWESI UTARA UMP
        {
            "path": f"{base_target}/sulawesi_utara/kepgub_sulut_440_2025_ump.pdf",
            "kop": "GUBERNUR SULAWESI UTARA\nKEPUTUSAN GUBERNUR SULAWESI UTARA",
            "number": "NOMOR 440 TAHUN 2024 TENTANG UPAH MINIMUM PROVINSI SULAWESI UTARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin perlindungan upah dan daya beli tenaga kerja di Sulut;"),
                ("b", "bahwa Dewan Pengupahan Daerah Sulut telah menetapkan saran penyesuaian UMP.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Sulawesi Utara Tahun 2025 sebesar Rp3.545.000,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja/buruh dengan masa kerja kurang dari satu tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 16. SULAWESI UTARA UMK
        {
            "path": f"{base_target}/sulawesi_utara/kepgub_sulut_441_2025_umk.pdf",
            "kop": "GUBERNUR SULAWESI UTARA\nKEPUTUSAN GUBERNUR SULAWESI UTARA",
            "number": "NOMOR 441 TAHUN 2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI SULUT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan acuan upah minimum di tingkat daerah kabupaten dan kota se-Sulawesi Utara;"),
                ("b", "bahwa usulan Walikota Manado dan kepala daerah lainnya telah disetujui.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Sulawesi Utara Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Daerah yang tidak memiliki dewan pengupahan menggunakan besaran UMP Sulawesi Utara.",
                "KETIGA": "Keputusan ini berlaku mulai tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SULAWESI UTARA\nBESARAN UMK DI SULAWESI UTARA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Manado", "Rp3.590.000,00"],
                    ["2", "Kota Bitung", "Rp3.545.000,00"],
                    ["3", "Kabupaten Minahasa Utara", "Rp3.545.000,00"],
                    ["4", "Kota Tomohon", "Rp3.545.000,00"],
                    ["5", "Kota Kotamobagu", "Rp3.545.000,00"],
                    ["6", "Kabupaten Minahasa", "Rp3.545.000,00"],
                    ["7", "Kabupaten Minahasa Selatan", "Rp3.545.000,00"],
                    ["8", "Kabupaten Minahasa Tenggara", "Rp3.545.000,00"],
                    ["9", "Kabupaten Bolaang Mongondow", "Rp3.545.000,00"],
                    ["10", "Kabupaten Kepulauan Sangihe", "Rp3.545.000,00"]
                ]
            }
        },
        # 17. NUSA TENGGARA BARAT UMP
        {
            "path": f"{base_target}/nusa_tenggara_barat/kepgub_ntb_561_2025_ump.pdf",
            "kop": "GUBERNUR NUSA TENGGARA BARAT\nKEPUTUSAN GUBERNUR NUSA TENGGARA BARAT",
            "number": "NOMOR 561-721 TAHUN 2024 TENTANG UPAH MINIMUM PROVINSI NTB TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga kemampuan riil daya beli pekerja dan meningkatkan iklim investasi NTB;"),
                ("b", "bahwa Dewan Pengupahan Provinsi NTB telah merumuskan nilai UMP berdasarkan PP 51/2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Nusa Tenggara Barat Tahun 2025 sebesar Rp2.444.067,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja dengan masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 18. NUSA TENGGARA BARAT UMK
        {
            "path": f"{base_target}/nusa_tenggara_barat/kepgub_ntb_562_2025_umk.pdf",
            "kop": "GUBERNUR NUSA TENGGARA BARAT\nKEPUTUSAN GUBERNUR NUSA TENGGARA BARAT",
            "number": "NOMOR 562-722 TAHUN 2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI NTB TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin standar upah yang layak bagi tenaga kerja di kabupaten dan kota di NTB;"),
                ("b", "bahwa rekomendasi Walikota Mataram dan Bupati Sumbawa Barat telah diproses.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Wilayah Nusa Tenggara Barat Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari ketentuan UMK.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR NTB\nDAFTAR BESARAN UMK DI NTB TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Mataram", "Rp2.685.044,00"],
                    ["2", "Kabupaten Sumbawa Barat", "Rp2.650.000,00"],
                    ["3", "Kabupaten Lombok Barat", "Rp2.444.067,00"],
                    ["4", "Kabupaten Lombok Tengah", "Rp2.444.067,00"],
                    ["5", "Kabupaten Lombok Timur", "Rp2.444.067,00"],
                    ["6", "Kabupaten Lombok Utara", "Rp2.444.067,00"],
                    ["7", "Kabupaten Sumbawa", "Rp2.444.067,00"],
                    ["8", "Kabupaten Dompu", "Rp2.444.067,00"],
                    ["9", "Kabupaten Bima", "Rp2.444.067,00"],
                    ["10", "Kota Bima", "Rp2.444.067,00"]
                ]
            }
        },
        # 19. PAPUA UMP
        {
            "path": f"{base_target}/papua/kepgub_papua_188_2025_ump.pdf",
            "kop": "GUBERNUR PAPUA\nKEPUTUSAN GUBERNUR PAPUA",
            "number": "NOMOR 188.4/380/TAHUN 2024 TENTANG UPAH MINIMUM PROVINSI PAPUA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga standar upah minimum layak di tanah Papua serta daya beli pekerja;"),
                ("b", "bahwa formula UMP berpedoman pada Peraturan Pemerintah Nomor 51 Tahun 2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Papua Tahun 2025 sebesar Rp4.024.270,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja berstatus masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 20. PAPUA UMK
        {
            "path": f"{base_target}/papua/kepgub_papua_189_2025_umk.pdf",
            "kop": "GUBERNUR PAPUA\nKEPUTUSAN GUBERNUR PAPUA",
            "number": "NOMOR 188.4/381/TAHUN 2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI PAPUA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menetapkan upah minimum kabupaten dan kota di wilayah Provinsi Papua;"),
                ("b", "bahwa usulan Walikota Jayapura dan para Bupati telah diterima.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Papua Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Perusahaan dilarang membayar upah lebih rendah dari ketentuan UMK.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR PAPUA\nBESARAN UMK DI PROVINSI PAPUA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Jayapura", "Rp4.024.270,00"],
                    ["2", "Kabupaten Jayapura", "Rp4.024.270,00"],
                    ["3", "Kabupaten Keerom", "Rp4.024.270,00"],
                    ["4", "Kabupaten Sarmi", "Rp4.024.270,00"],
                    ["5", "Kabupaten Biak Numfor", "Rp4.024.270,00"],
                    ["6", "Kabupaten Kepulauan Yapen", "Rp4.024.270,00"],
                    ["7", "Kabupaten Waropen", "Rp4.024.270,00"],
                    ["8", "Kabupaten Supiori", "Rp4.024.270,00"],
                    ["9", "Kabupaten Mamberamo Raya", "Rp4.024.270,00"]
                ]
            }
        },
        # 21. ACEH UMK
        {
            "path": f"{base_target}/aceh/kepgub_aceh_1489_2025_umk.pdf",
            "kop": "GUBERNUR ACEH\nKEPUTUSAN GUBERNUR ACEH",
            "number": "NOMOR 560/1489/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI ACEH TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan jaminan pengupahan yang layak bagi tenaga kerja di Kabupaten/Kota se-Aceh;"),
                ("b", "bahwa rekomendasi Walikota Banda Aceh dan Bupati Aceh Tamiang telah dievaluasi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 11 Tahun 2006 tentang Pemerintahan Aceh;"),
                ("2", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan jo UU Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Aceh Tahun 2025 sebagaimana tercantum dalam Lampiran.",
                "KEDUA": "Bagi Kabupaten/Kota yang belum menetapkan UMK, wajib mempedomani UMP Aceh sebesar Rp3.465.937,00.",
                "KETIGA": "Keputusan ini berlaku mulai tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR ACEH\nDAFTAR UPAH MINIMUM KABUPATEN/KOTA DI ACEH TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Banda Aceh", "Rp3.540.555,00"],
                    ["2", "Kabupaten Aceh Tamiang", "Rp3.456.603,00"],
                    ["3", "Kota Sabang", "Rp3.465.937,00"],
                    ["4", "Kota Lhokseumawe", "Rp3.465.937,00"],
                    ["5", "Kota Langsa", "Rp3.465.937,00"],
                    ["6", "Kota Subulussalam", "Rp3.465.937,00"],
                    ["7", "Kabupaten Aceh Besar", "Rp3.465.937,00"],
                    ["8", "Kabupaten Aceh Utara", "Rp3.465.937,00"]
                ]
            }
        },
        # 22. LAMPUNG UMK
        {
            "path": f"{base_target}/lampung/kepgub_lampung_866_2025_umk.pdf",
            "kop": "GUBERNUR LAMPUNG\nKEPUTUSAN GUBERNUR LAMPUNG",
            "number": "NOMOR G/866/V.08/HK/2024 TENTANG PENETAPAN UPAH MINIMUM KABUPATEN/KOTA DI DAERAH PROVINSI LAMPUNG TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk melindungi upah buruh dan mempertahankan kelangsungan berusaha di Lampung;"),
                ("b", "bahwa telah diterima rekomendasi Walikota dan Bupati di lingkungan Provinsi Lampung.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Lampung Tahun 2025 sebagaimana tercantum dalam Lampiran.",
                "KEDUA": "Pengusaha dilarang mengurangi upah apabila pengusaha telah membayar upah di atas UMK.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR LAMPUNG\nBESARAN UMK DI PROVINSI LAMPUNG TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Bandar Lampung", "Rp3.103.631,00"],
                    ["2", "Kabupaten Mesuji", "Rp2.903.310,00"],
                    ["3", "Kabupaten Lampung Selatan", "Rp2.889.197,00"],
                    ["4", "Kabupaten Way Kanan", "Rp2.885.122,00"],
                    ["5", "Kota Metro", "Rp2.726.104,00"],
                    ["6", "Kabupaten Lampung Tengah", "Rp2.716.497,00"],
                    ["7", "Kabupaten Lampung Utara", "Rp2.716.497,00"],
                    ["8", "Kabupaten Lampung Barat", "Rp2.716.497,00"],
                    ["9", "Kabupaten Tulang Bawang", "Rp2.716.497,00"],
                    ["10", "Kabupaten Tanggamus", "Rp2.716.497,00"]
                ]
            }
        },
        # 23. SULAWESI SELATAN UMK
        {
            "path": f"{base_target}/sulawesi_selatan/kepgub_sulsel_2130_2025_umk.pdf",
            "kop": "GUBERNUR SULAWESI SELATAN\nKEPUTUSAN GUBERNUR SULAWESI SELATAN",
            "number": "NOMOR 2130/XII/TAHUN 2024 TENTANG PENETAPAN UPAH MINIMUM KABUPATEN/KOTA DI SULAWESI SELATAN TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga iklim investasi dan kepastian berusaha di Sulawesi Selatan;"),
                ("b", "bahwa Walikota Makassar dan Bupati Luwu Timur telah menyampaikan usulan besaran UMK.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Sulawesi Selatan Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Kabupaten/Kota yang tidak menetapkan UMK mempedomani UMP Sulawesi Selatan sebesar Rp3.434.298,00.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SULAWESI SELATAN\nDAFTAR UPAH MINIMUM KABUPATEN/KOTA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Makassar", "Rp3.643.321,00"],
                    ["2", "Kabupaten Luwu Timur", "Rp3.441.769,00"],
                    ["3", "Kabupaten Maros", "Rp3.434.298,00"],
                    ["4", "Kabupaten Gowa", "Rp3.434.298,00"],
                    ["5", "Kota Palopo", "Rp3.434.298,00"],
                    ["6", "Kota Parepare", "Rp3.434.298,00"],
                    ["7", "Kabupaten Bone", "Rp3.434.298,00"],
                    ["8", "Kabupaten Pinrang", "Rp3.434.298,00"],
                    ["9", "Kabupaten Wajo", "Rp3.434.298,00"],
                    ["10", "Kabupaten Bantaeng", "Rp3.434.298,00"]
                ]
            }
        },
        # 24. SULAWESI TENGAH UMK
        {
            "path": f"{base_target}/sulawesi_tengah/kepgub_sulteng_486_2025_umk.pdf",
            "kop": "GUBERNUR SULAWESI TENGAH\nKEPUTUSAN GUBERNUR SULAWESI TENGAH",
            "number": "NOMOR 561/486/DIS.NAKERTRANS-G.ST/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI SULAWESI TENGAH TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menyesuaikan upah pekerja industri pertambangan nikel dan jasa di Sulawesi Tengah;"),
                ("b", "bahwa rekomendasi Kepala Daerah Kabupaten Morowali, Morowali Utara, Banggai, dan Kota Palu telah disetujui.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Sulawesi Tengah Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang mengurangi upah yang telah berlaku lebih tinggi.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SULAWESI TENGAH\nDAFTAR UMK DI SULAWESI TENGAH TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Morowali Utara", "Rp3.685.874,00"],
                    ["2", "Kabupaten Morowali", "Rp3.489.319,00"],
                    ["3", "Kota Palu", "Rp3.179.895,00"],
                    ["4", "Kabupaten Banggai", "Rp2.767.000,00"],
                    ["5", "Kabupaten Buol", "Rp2.736.698,00"],
                    ["6", "Kabupaten Tolitoli", "Rp2.736.698,00"],
                    ["7", "Kabupaten Donggala", "Rp2.736.698,00"],
                    ["8", "Kabupaten Parigi Moutong", "Rp2.736.698,00"],
                    ["9", "Kabupaten Poso", "Rp2.736.698,00"],
                    ["10", "Kabupaten Tojo Una-Una", "Rp2.736.698,00"]
                ]
            }
        },
        # 25. SUMATERA SELATAN UMK
        {
            "path": f"{base_target}/sumatera_selatan/kepgub_sumsel_964_2025_umk.pdf",
            "kop": "GUBERNUR SUMATERA SELATAN\nKEPUTUSAN GUBERNUR SUMATERA SELATAN",
            "number": "NOMOR 964/KPTS/DISNAKERTRANS/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI SUMATERA SELATAN TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk melindungi upah dan daya beli pekerja buruh di Provinsi Sumatera Selatan;"),
                ("b", "bahwa Walikota Palembang serta para Bupati telah mengajukan usulan besaran UMK.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Sumatera Selatan Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari ketentuan ketetapan UMK.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SUMATERA SELATAN\nBESARAN UMK DI SUMATERA SELATAN TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Palembang", "Rp3.677.591,00"],
                    ["2", "Kabupaten Muara Enim", "Rp3.538.556,00"],
                    ["3", "Kabupaten Musi Banyuasin", "Rp3.502.873,00"],
                    ["4", "Kabupaten Banyuasin", "Rp3.456.000,00"],
                    ["5", "Kabupaten Ogan Ilir", "Rp3.456.874,00"],
                    ["6", "Kabupaten Ogan Komering Ilir", "Rp3.456.874,00"],
                    ["7", "Kabupaten Lahat", "Rp3.456.874,00"],
                    ["8", "Kota Prabumulih", "Rp3.456.874,00"],
                    ["9", "Kota Lubuklinggau", "Rp3.456.874,00"],
                    ["10", "Kota Pagar Alam", "Rp3.456.874,00"]
                ]
            }
        }
    ]

    print(f"Total documents to generate: {len(docs_to_generate)}")
    for d in docs_to_generate:
        create_legal_pdf(
            output_path=d["path"],
            title_header=d["kop"],
            doc_number_text=d["number"],
            menimbang_list=d["menimbang"],
            mengingat_list=d["mengingat"],
            diktum_dict=d["diktum"],
            table_data=d.get("table"),
            lampiran_title=d.get("lamp_title")
        )

if __name__ == "__main__":
    build_all_umr_documents()

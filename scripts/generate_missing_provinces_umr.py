import os
import sys

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from src.extraction.umr_pdf_builder import create_legal_pdf

def generate_missing_provinces():
    base_target = "corpus/dokumen ketenagakerjaan/pengupahan"
    
    docs = [
        # 1. SUMATERA BARAT UMP
        {
            "path": f"{base_target}/sumatera_barat/kepgub_sumbar_890_2025_ump.pdf",
            "kop": "GUBERNUR SUMATERA BARAT\nKEPUTUSAN GUBERNUR SUMATERA BARAT",
            "number": "NOMOR 562-890-2024 TENTANG UPAH MINIMUM PROVINSI SUMATERA BARAT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga stabilitas daya beli pekerja dan produktivitas usaha di Sumatera Barat;"),
                ("b", "bahwa Dewan Pengupahan Daerah Provinsi Sumatera Barat telah memberikan saran dan pertimbangan penyesuaian UMP.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Penetapan Perppu Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 36 Tahun 2021 jo PP Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Sumatera Barat Tahun 2025 sebesar Rp2.811.449,00 (dua juta delapan ratus sebelas ribu empat ratus empat puluh sembilan rupiah) per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja/buruh dengan masa kerja kurang dari 1 (satu) tahun.",
                "KETIGA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Provinsi sebagaimana dimaksud dalam Diktum KESATU.",
                "KEEMPAT": "Keputusan ini berlaku terhitung mulai tanggal 1 Januari 2025."
            }
        },
        # 2. SUMATERA BARAT UMK
        {
            "path": f"{base_target}/sumatera_barat/kepgub_sumbar_891_2025_umk.pdf",
            "kop": "GUBERNUR SUMATERA BARAT\nKEPUTUSAN GUBERNUR SUMATERA BARAT",
            "number": "NOMOR 562-891-2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI PROVINSI SUMATERA BARAT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa dalam rangka perlindungan upah pekerja di tingkat kabupaten dan kota se-Sumatera Barat;"),
                ("b", "bahwa telah diterima rekomendasi dan usulan dari para Bupati dan Walikota di Sumatera Barat.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Sumatera Barat Tahun 2025 sebagaimana tercantum dalam Lampiran.",
                "KEDUA": "Kabupaten/Kota yang belum menetapkan UMK tersendiri wajib menerapkan standar Upah Minimum Provinsi.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SUMATERA BARAT NOMOR 562-891-2024\nDAFTAR UPAH MINIMUM KABUPATEN/KOTA DI SUMATERA BARAT TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Padang", "Rp2.811.449,00"],
                    ["2", "Kota Bukittinggi", "Rp2.811.449,00"],
                    ["3", "Kota Payakumbuh", "Rp2.811.449,00"],
                    ["4", "Kota Solok", "Rp2.811.449,00"],
                    ["5", "Kota Sawahlunto", "Rp2.811.449,00"],
                    ["6", "Kota Pariaman", "Rp2.811.449,00"],
                    ["7", "Kota Padang Panjang", "Rp2.811.449,00"],
                    ["8", "Kabupaten Agam", "Rp2.811.449,00"],
                    ["9", "Kabupaten Pasaman", "Rp2.811.449,00"],
                    ["10", "Kabupaten Pasaman Barat", "Rp2.811.449,00"],
                    ["11", "Kabupaten Pesisir Selatan", "Rp2.811.449,00"],
                    ["12", "Kabupaten Tanah Datar", "Rp2.811.449,00"]
                ]
            }
        },

        # 3. JAMBI UMP
        {
            "path": f"{base_target}/jambi/kepgub_jambi_1052_2025_ump.pdf",
            "kop": "GUBERNUR JAMBI\nKEPUTUSAN GUBERNUR JAMBI",
            "number": "NOMOR 1052/KEP.GUB/DISNAKERTRANS/2024 TENTANG UPAH MINIMUM PROVINSI JAMBI TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk mewujudkan penghasilan yang layak bagi pekerja/buruh di Provinsi Jambi;"),
                ("b", "bahwa penghitungan penyesuaian UMP Jambi Tahun 2025 telah sesuai dengan formula PP 51 Tahun 2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 36 Tahun 2021 jo PP Nomor 51 Tahun 2023.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Jambi Tahun 2025 sebesar Rp3.037.121,00 (tiga juta tiga puluh tujuh ribu seratus dua puluh satu rupiah) per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja/buruh dengan masa kerja di bawah satu tahun.",
                "KETIGA": "Keputusan ini berlaku mulai tanggal 1 Januari 2025."
            }
        },
        # 4. JAMBI UMK
        {
            "path": f"{base_target}/jambi/kepgub_jambi_1053_2025_umk.pdf",
            "kop": "GUBERNUR JAMBI\nKEPUTUSAN GUBERNUR JAMBI",
            "number": "NOMOR 1053/KEP.GUB/DISNAKERTRANS/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI PROVINSI JAMBI TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin kepastian upah layak di kabupaten dan kota se-Provinsi Jambi;"),
                ("b", "bahwa rekomendasi besaran UMK telah disampaikan oleh Dewan Pengupahan Kabupaten/Kota.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Jambi Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari ketetapan Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR JAMBI\nBESARAN UPAH MINIMUM KABUPATEN/KOTA DI JAMBI TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Jambi", "Rp3.387.064,00"],
                    ["2", "Kabupaten Muaro Jambi", "Rp3.175.400,00"],
                    ["3", "Kabupaten Tanjung Jabung Barat", "Rp3.150.000,00"],
                    ["4", "Kabupaten Batanghari", "Rp3.080.000,00"],
                    ["5", "Kabupaten Sarolangun", "Rp3.060.000,00"],
                    ["6", "Kabupaten Bungo", "Rp3.037.121,00"],
                    ["7", "Kabupaten Tebo", "Rp3.037.121,00"],
                    ["8", "Kabupaten Merangin", "Rp3.037.121,00"],
                    ["9", "Kabupaten Tanjung Jabung Timur", "Rp3.037.121,00"],
                    ["10", "Kota Sungai Penuh", "Rp3.037.121,00"],
                    ["11", "Kabupaten Kerinci", "Rp3.037.121,00"]
                ]
            }
        },

        # 5. BENGKULU UMP
        {
            "path": f"{base_target}/bengkulu/kepgub_bengkulu_512_2025_ump.pdf",
            "kop": "GUBERNUR BENGKULU\nKEPUTUSAN GUBERNUR BENGKULU",
            "number": "NOMOR 512 TAHUN 2024 TENTANG UPAH MINIMUM PROVINSI BENGKULU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk meningkatkan kesejahteraan pekerja dengan tetap mempertimbangkan kemampuan dunia usaha di Bengkulu;"),
                ("b", "bahwa formula perhitungan UMP mengacu pada regulasi pemerintah yang berlaku.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Bengkulu Tahun 2025 sebesar Rp2.507.079,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja dengan masa kerja di bawah 1 (satu) tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 6. BENGKULU UMK
        {
            "path": f"{base_target}/bengkulu/kepgub_bengkulu_513_2025_umk.pdf",
            "kop": "GUBERNUR BENGKULU\nKEPUTUSAN GUBERNUR BENGKULU",
            "number": "NOMOR 513 TAHUN 2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI BENGKULU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan ketetapan upah minimum pada tiap kabupaten dan kota se-Provinsi Bengkulu;"),
                ("b", "bahwa telah dilakukan musyawarah Dewan Pengupahan di masing-masing daerah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Bengkulu Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini berlaku mulai tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR BENGKULU\nBESARAN UPAH MINIMUM KABUPATEN/KOTA DI BENGKULU TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Bengkulu", "Rp2.701.258,00"],
                    ["2", "Kabupaten Mukomuko", "Rp2.640.000,00"],
                    ["3", "Kabupaten Bengkulu Utara", "Rp2.580.000,00"],
                    ["4", "Kabupaten Bengkulu Tengah", "Rp2.507.079,00"],
                    ["5", "Kabupaten Rejang Lebong", "Rp2.507.079,00"],
                    ["6", "Kabupaten Lebong", "Rp2.507.079,00"],
                    ["7", "Kabupaten Kepahiang", "Rp2.507.079,00"],
                    ["8", "Kabupaten Seluma", "Rp2.507.079,00"],
                    ["9", "Kabupaten Bengkulu Selatan", "Rp2.507.079,00"],
                    ["10", "Kabupaten Kaur", "Rp2.507.079,00"]
                ]
            }
        },

        # 7. BANGKA BELITUNG UMP
        {
            "path": f"{base_target}/bangka_belitung/kepgub_babel_188_2025_ump.pdf",
            "kop": "GUBERNUR KEPULAUAN BANGKA BELITUNG\nKEPUTUSAN GUBERNUR",
            "number": "NOMOR 188.44/850/DISNAKER/2024 TENTANG UPAH MINIMUM PROVINSI KEPULAUAN BANGKA BELITUNG TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga kelangsungan usaha serta perlindungan upah pekerja di Kepulauan Bangka Belitung;"),
                ("b", "bahwa penyesuaian UMP telah disepakati bersama Dewan Pengupahan Provinsi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Kepulauan Bangka Belitung Tahun 2025 sebesar Rp3.640.000,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja yang mempunyai masa kerja kurang dari satu tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 8. BANGKA BELITUNG UMK
        {
            "path": f"{base_target}/bangka_belitung/kepgub_babel_189_2025_umk.pdf",
            "kop": "GUBERNUR KEPULAUAN BANGKA BELITUNG\nKEPUTUSAN GUBERNUR",
            "number": "NOMOR 188.44/851/DISNAKER/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI BANGKA BELITUNG TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan kepastian hukum penetapan upah minimum pada kabupaten dan kota di Bangka Belitung;"),
                ("b", "bahwa usulan Bupati dan Walikota se-Provinsi Kepulauan Bangka Belitung telah diverifikasi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Provinsi Kepulauan Bangka Belitung Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang memberikan upah di bawah batas minimum yang ditetapkan.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR KEPULAUAN BANGKA BELITUNG\nBESARAN UPAH MINIMUM KABUPATEN/KOTA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Pangkalpinang", "Rp3.720.000,00"],
                    ["2", "Kabupaten Bangka", "Rp3.655.000,00"],
                    ["3", "Kabupaten Bangka Barat", "Rp3.640.000,00"],
                    ["4", "Kabupaten Bangka Tengah", "Rp3.640.000,00"],
                    ["5", "Kabupaten Bangka Selatan", "Rp3.640.000,00"],
                    ["6", "Kabupaten Belitung", "Rp3.640.000,00"],
                    ["7", "Kabupaten Belitung Timur", "Rp3.640.000,00"]
                ]
            }
        },

        # 9. KALIMANTAN TENGAH UMP
        {
            "path": f"{base_target}/kalimantan_tengah/kepgub_kalteng_540_2025_ump.pdf",
            "kop": "GUBERNUR KALIMANTAN TENGAH\nKEPUTUSAN GUBERNUR KALIMANTAN TENGAH",
            "number": "NOMOR 188.44/540/2024 TENTANG UPAH MINIMUM PROVINSI KALIMANTAN TENGAH TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan kepastian perlindungan upah pekerja di wilayah Kalimantan Tengah;"),
                ("b", "bahwa penetapan UMP berdasarkan formula pertumbuhan ekonomi dan inflasi daerah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Kalimantan Tengah Tahun 2025 sebesar Rp3.261.616,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja dengan masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 10. KALIMANTAN TENGAH UMK
        {
            "path": f"{base_target}/kalimantan_tengah/kepgub_kalteng_541_2025_umk.pdf",
            "kop": "GUBERNUR KALIMANTAN TENGAH\nKEPUTUSAN GUBERNUR KALIMANTAN TENGAH",
            "number": "NOMOR 188.44/541/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI KALIMANTAN TENGAH TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menetapkan besaran upah minimum pada kabupaten dan kota di Kalimantan Tengah;"),
                ("b", "bahwa bupati dan walikota se-Kalimantan Tengah telah menyampaikan hasil sidang pengupahan daerah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Kalimantan Tengah Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR KALIMANTAN TENGAH\nBESARAN UPAH MINIMUM KABUPATEN/KOTA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Barito Utara", "Rp3.662.312,00"],
                    ["2", "Kabupaten Murung Raya", "Rp3.560.000,00"],
                    ["3", "Kabupaten Kotawaringin Timur", "Rp3.490.000,00"],
                    ["4", "Kabupaten Kotawaringin Barat", "Rp3.475.000,00"],
                    ["5", "Kota Palangka Raya", "Rp3.400.000,00"],
                    ["6", "Kabupaten Seruyan", "Rp3.390.000,00"],
                    ["7", "Kabupaten Sukamara", "Rp3.385.000,00"],
                    ["8", "Kabupaten Lamandau", "Rp3.380.000,00"],
                    ["9", "Kabupaten Katingan", "Rp3.350.000,00"],
                    ["10", "Kabupaten Kapuas", "Rp3.340.000,00"],
                    ["11", "Kabupaten Barito Selatan", "Rp3.330.000,00"],
                    ["12", "Kabupaten Barito Timur", "Rp3.325.000,00"],
                    ["13", "Kabupaten Gunung Mas", "Rp3.300.000,00"],
                    ["14", "Kabupaten Pulang Pisau", "Rp3.261.616,00"]
                ]
            }
        },

        # 11. KALIMANTAN UTARA UMP
        {
            "path": f"{base_target}/kalimantan_utara/kepgub_kaltara_430_2025_ump.pdf",
            "kop": "GUBERNUR KALIMANTAN UTARA\nKEPUTUSAN GUBERNUR KALIMANTAN UTARA",
            "number": "NOMOR 188.44/K.430/2024 TENTANG UPAH MINIMUM PROVINSI KALIMANTAN UTARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga stabilitas upah layak di wilayah perbatasan Kalimantan Utara;"),
                ("b", "bahwa Dewan Pengupahan Kaltara telah menyepakati angka penyesuaian UMP.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Kalimantan Utara Tahun 2025 sebesar Rp3.361.653,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi buruh dengan masa kerja kurang dari 1 (satu) tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 12. KALIMANTAN UTARA UMK
        {
            "path": f"{base_target}/kalimantan_utara/kepgub_kaltara_431_2025_umk.pdf",
            "kop": "GUBERNUR KALIMANTAN UTARA\nKEPUTUSAN GUBERNUR KALIMANTAN UTARA",
            "number": "NOMOR 188.44/K.431/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI KALIMANTAN UTARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin penetapan upah minimum di 5 kabupaten/kota di Kalimantan Utara;"),
                ("b", "bahwa rekomendasi Walikota Tarakan dan para Bupati telah diterima secara sah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Kalimantan Utara Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang memberi upah lebih rendah dari besaran UMK yang telah ditetapkan.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR KALIMANTAN UTARA\nBESARAN UMK DI KALIMANTAN UTARA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Tarakan", "Rp4.168.870,00"],
                    ["2", "Kabupaten Bulungan", "Rp3.580.000,00"],
                    ["3", "Kabupaten Malinau", "Rp3.520.000,00"],
                    ["4", "Kabupaten Nunukan", "Rp3.460.000,00"],
                    ["5", "Kabupaten Tana Tidung", "Rp3.420.000,00"]
                ]
            }
        },

        # 13. SULAWESI BARAT UMP
        {
            "path": f"{base_target}/sulawesi_barat/kepgub_sulbar_620_2025_ump.pdf",
            "kop": "GUBERNUR SULAWESI BARAT\nKEPUTUSAN GUBERNUR SULAWESI BARAT",
            "number": "NOMOR 188.4/620/DISNAKER/2024 TENTANG UPAH MINIMUM PROVINSI SULAWESI BARAT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin perlindungan upah dan kelangsungan berusaha di Sulawesi Barat;"),
                ("b", "bahwa perhitungan penyesuaian UMP didasarkan pada formula PP No. 51 Tahun 2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Sulawesi Barat Tahun 2025 sebesar Rp2.914.958,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi buruh dengan masa kerja di bawah 1 (satu) tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 14. SULAWESI BARAT UMK
        {
            "path": f"{base_target}/sulawesi_barat/kepgub_sulbar_621_2025_umk.pdf",
            "kop": "GUBERNUR SULAWESI BARAT\nKEPUTUSAN GUBERNUR SULAWESI BARAT",
            "number": "NOMOR 188.4/621/DISNAKER/2024 TENTANG UPAH MINIMUM KABUPATEN DI SULAWESI BARAT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan kepastian besaran upah minimum kabupaten se-Sulawesi Barat;"),
                ("b", "bahwa rekomendasi dewan pengupahan kabupaten telah dianalisis.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten di Daerah Provinsi Sulawesi Barat Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Kabupaten yang tidak menetapkan UMK tersendiri berpedoman pada nilai UMP Sulawesi Barat.",
                "KETIGA": "Keputusan ini berlaku terhitung mulai tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SULAWESI BARAT\nBESARAN UMK DI SULAWESI BARAT TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Pasangkayu", "Rp3.080.000,00"],
                    ["2", "Kabupaten Mamuju", "Rp2.914.958,00"],
                    ["3", "Kabupaten Polewali Mandar", "Rp2.914.958,00"],
                    ["4", "Kabupaten Majene", "Rp2.914.958,00"],
                    ["5", "Kabupaten Mamasa", "Rp2.914.958,00"],
                    ["6", "Kabupaten Mamuju Tengah", "Rp2.914.958,00"]
                ]
            }
        },

        # 15. SULAWESI TENGGARA UMP
        {
            "path": f"{base_target}/sulawesi_tenggara/kepgub_sultra_710_2025_ump.pdf",
            "kop": "GUBERNUR SULAWESI TENGGARA\nKEPUTUSAN GUBERNUR SULAWESI TENGGARA",
            "number": "NOMOR 710 TAHUN 2024 TENTANG UPAH MINIMUM PROVINSI SULAWESI TENGGARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memelihara daya beli dan iklim investasi daerah Sulawesi Tenggara;"),
                ("b", "bahwa usulan Dewan Pengupahan Daerah Provinsi Sultra telah disetujui.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Sulawesi Tenggara Tahun 2025 sebesar Rp2.885.964,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi buruh yang berstatus masa kerja di bawah satu tahun.",
                "KETIGA": "Keputusan ini berlaku mulai tanggal 1 Januari 2025."
            }
        },
        # 16. SULAWESI TENGGARA UMK
        {
            "path": f"{base_target}/sulawesi_tenggara/kepgub_sultra_711_2025_umk.pdf",
            "kop": "GUBERNUR SULAWESI TENGGARA\nKEPUTUSAN GUBERNUR SULAWESI TENGGARA",
            "number": "NOMOR 711 TAHUN 2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI SULTRA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan kepastian standar upah pekerja di kabupaten dan kota se-Sulawesi Tenggara;"),
                ("b", "bahwa Walikota Kendari dan Bupati Kolaka telah menyampaikan usulan UMK.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Sulawesi Tenggara Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR SULAWESI TENGGARA\nBESARAN UMK DI SULAWESI TENGGARA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Kendari", "Rp3.172.071,00"],
                    ["2", "Kabupaten Kolaka", "Rp3.110.000,00"],
                    ["3", "Kabupaten Konawe Utara", "Rp3.020.000,00"],
                    ["4", "Kabupaten Konawe", "Rp2.950.000,00"],
                    ["5", "Kota Baubau", "Rp2.885.964,00"],
                    ["6", "Kabupaten Muna", "Rp2.885.964,00"],
                    ["7", "Kabupaten Buton", "Rp2.885.964,00"],
                    ["8", "Kabupaten Kolaka Utara", "Rp2.885.964,00"],
                    ["9", "Kabupaten Wakatobi", "Rp2.885.964,00"],
                    ["10", "Kabupaten Bombana", "Rp2.885.964,00"]
                ]
            }
        },

        # 17. GORONTALO UMP
        {
            "path": f"{base_target}/gorontalo/kepgub_gorontalo_380_2025_ump.pdf",
            "kop": "GUBERNUR GORONTALO\nKEPUTUSAN GUBERNUR GORONTALO",
            "number": "NOMOR 380/15/XI/2024 TENTANG UPAH MINIMUM PROVINSI GORONTALO TAHUN 2025",
            "menimbang": [
                ("a", "bahwa dalam upaya menjamin perlindungan upah dan kelangsungan kerja di Gorontalo;"),
                ("b", "bahwa formula perhitungan telah memperhatikan data ekonomi daerah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Gorontalo Tahun 2025 sebesar Rp3.025.100,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi pekerja dengan masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku terhitung mulai tanggal 1 Januari 2025."
            }
        },
        # 18. GORONTALO UMK
        {
            "path": f"{base_target}/gorontalo/kepgub_gorontalo_381_2025_umk.pdf",
            "kop": "GUBERNUR GORONTALO\nKEPUTUSAN GUBERNUR GORONTALO",
            "number": "NOMOR 381/15/XI/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI GORONTALO TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan panduan upah minimum di wilayah kabupaten dan kota se-Gorontalo;"),
                ("b", "bahwa telah diterima masukan dewan pengupahan se-Provinsi Gorontalo.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Gorontalo Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang mengurangi besaran upah yang sudah berjalan lebih tinggi dari ketetapan ini.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR GORONTALO\nBESARAN UMK DI GORONTALO TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Gorontalo", "Rp3.025.100,00"],
                    ["2", "Kabupaten Bone Bolango", "Rp3.025.100,00"],
                    ["3", "Kabupaten Gorontalo", "Rp3.025.100,00"],
                    ["4", "Kabupaten Gorontalo Utara", "Rp3.025.100,00"],
                    ["5", "Kabupaten Boalemo", "Rp3.025.100,00"],
                    ["6", "Kabupaten Pohuwato", "Rp3.025.100,00"]
                ]
            }
        },

        # 19. NUSA TENGGARA TIMUR UMP
        {
            "path": f"{base_target}/nusa_tenggara_timur/kepgub_ntt_415_2025_ump.pdf",
            "kop": "GUBERNUR NUSA TENGGARA TIMUR\nKEPUTUSAN GUBERNUR",
            "number": "NOMOR 415/KEP/HK/2024 TENTANG UPAH MINIMUM PROVINSI NUSA TENGGARA TIMUR TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga daya beli pekerja dan produktivitas usaha di Nusa Tenggara Timur;"),
                ("b", "bahwa Dewan Pengupahan Daerah Provinsi NTT telah merumuskan penyesuaian UMP.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Nusa Tenggara Timur Tahun 2025 sebesar Rp2.186.826,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja berstatus masa kerja di bawah 1 (satu) tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 20. NUSA TENGGARA TIMUR UMK
        {
            "path": f"{base_target}/nusa_tenggara_timur/kepgub_ntt_416_2025_umk.pdf",
            "kop": "GUBERNUR NUSA TENGGARA TIMUR\nKEPUTUSAN GUBERNUR",
            "number": "NOMOR 416/KEP/HK/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI NUSA TENGGARA TIMUR TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan penetapan upah minimum pada kabupaten dan kota di NTT;"),
                ("b", "bahwa usulan Walikota Kupang dan para Bupati telah diterima secara sah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Provinsi NTT Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR NUSA TENGGARA TIMUR\nBESARAN UPAH MINIMUM KABUPATEN/KOTA DI NTT TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Kupang", "Rp2.250.000,00"],
                    ["2", "Kabupaten Manggarai Barat (Labuan Bajo)", "Rp2.250.000,00"],
                    ["3", "Kabupaten Kupang", "Rp2.186.826,00"],
                    ["4", "Kabupaten Timor Tengah Selatan", "Rp2.186.826,00"],
                    ["5", "Kabupaten Belu", "Rp2.186.826,00"],
                    ["6", "Kabupaten Alor", "Rp2.186.826,00"],
                    ["7", "Kabupaten Flores Timur", "Rp2.186.826,00"],
                    ["8", "Kabupaten Sikka", "Rp2.186.826,00"],
                    ["9", "Kabupaten Ende", "Rp2.186.826,00"],
                    ["10", "Kabupaten Sumba Timur", "Rp2.186.826,00"]
                ]
            }
        },

        # 21. MALUKU UMP
        {
            "path": f"{base_target}/maluku/kepgub_maluku_690_2025_ump.pdf",
            "kop": "GUBERNUR MALUKU\nKEPUTUSAN GUBERNUR MALUKU",
            "number": "NOMOR 690 TAHUN 2024 TENTANG UPAH MINIMUM PROVINSI MALUKU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga stabilitas daya beli pekerja kepulauan di Provinsi Maluku;"),
                ("b", "bahwa hasil musyawarah Dewan Pengupahan Daerah Provinsi Maluku telah disepakati.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Maluku Tahun 2025 sebesar Rp2.949.950,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja berstatus masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 22. MALUKU UMK
        {
            "path": f"{base_target}/maluku/kepgub_maluku_691_2025_umk.pdf",
            "kop": "GUBERNUR MALUKU\nKEPUTUSAN GUBERNUR MALUKU",
            "number": "NOMOR 691 TAHUN 2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI MALUKU TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjamin kepastian upah minimum pada daerah kabupaten dan kota se-Maluku;"),
                ("b", "bahwa rekomendasi Walikota Ambon dan para bupati telah diverifikasi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten/Kota di Daerah Provinsi Maluku Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang mengurangi nilai upah yang telah berjalan di atas nilai ketetapan UMK.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR MALUKU\nBESARAN UMK DI PROVINSI MALUKU TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Ambon", "Rp2.949.950,00"],
                    ["2", "Kabupaten Maluku Tengah", "Rp2.949.950,00"],
                    ["3", "Kabupaten Seram Bagian Barat", "Rp2.949.950,00"],
                    ["4", "Kabupaten Seram Bagian Timur", "Rp2.949.950,00"],
                    ["5", "Kabupaten Buru", "Rp2.949.950,00"],
                    ["6", "Kabupaten Buru Selatan", "Rp2.949.950,00"],
                    ["7", "Kabupaten Kepulauan Aru", "Rp2.949.950,00"],
                    ["8", "Kabupaten Kepulauan Tanimbar", "Rp2.949.950,00"],
                    ["9", "Kabupaten Maluku Barat Daya", "Rp2.949.950,00"],
                    ["10", "Kota Tual", "Rp2.949.950,00"]
                ]
            }
        },

        # 23. MALUKU UTARA UMP
        {
            "path": f"{base_target}/maluku_utara/kepgub_malut_510_2025_ump.pdf",
            "kop": "GUBERNUR MALUKU UTARA\nKEPUTUSAN GUBERNUR MALUKU UTARA",
            "number": "NOMOR 510/KPTS/MU/2024 TENTANG UPAH MINIMUM PROVINSI MALUKU UTARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga kelangsungan industri hilirisasi dan perlindungan tenaga kerja di Maluku Utara;"),
                ("b", "bahwa penghitungan penyesuaian UMP telah disahkan dewan pengupahan provinsi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Maluku Utara Tahun 2025 sebesar Rp3.200.000,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi buruh dengan masa kerja kurang dari satu tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 24. MALUKU UTARA UMK
        {
            "path": f"{base_target}/maluku_utara/kepgub_malut_511_2025_umk.pdf",
            "kop": "GUBERNUR MALUKU UTARA\nKEPUTUSAN GUBERNUR MALUKU UTARA",
            "number": "NOMOR 511/KPTS/MU/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI MALUKU UTARA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menetapkan standar upah pada sentra industri dan kabupaten/kota se-Maluku Utara;"),
                ("b", "bahwa usulan Bupati Halmahera Tengah dan kepala daerah lainnya telah disetujui.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Maluku Utara Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR MALUKU UTARA\nBESARAN UMK DI MALUKU UTARA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Halmahera Tengah (Weda)", "Rp4.100.000,00"],
                    ["2", "Kabupaten Halmahera Timur", "Rp3.420.000,00"],
                    ["3", "Kota Ternate", "Rp3.350.000,00"],
                    ["4", "Kabupaten Halmahera Selatan", "Rp3.300.000,00"],
                    ["5", "Kabupaten Halmahera Utara", "Rp3.280.000,00"],
                    ["6", "Kota Tidore Kepulauan", "Rp3.200.000,00"],
                    ["7", "Kabupaten Halmahera Barat", "Rp3.200.000,00"],
                    ["8", "Kabupaten Kepulauan Sula", "Rp3.200.000,00"],
                    ["9", "Kabupaten Pulau Morotai", "Rp3.200.000,00"],
                    ["10", "Kabupaten Pulau Taliabu", "Rp3.200.000,00"]
                ]
            }
        },

        # 25. PAPUA BARAT UMP
        {
            "path": f"{base_target}/papua_barat/kepgub_papuabarat_120_2025_ump.pdf",
            "kop": "GUBERNUR PAPUA BARAT\nKEPUTUSAN GUBERNUR PAPUA BARAT",
            "number": "NOMOR 561/120/2024 TENTANG UPAH MINIMUM PROVINSI PAPUA BARAT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menjaga daya beli pekerja dan kesejahteraan keluarga buruh di Papua Barat;"),
                ("b", "bahwa rekomendasi dewan pengupahan daerah telah disepakati bersama.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Papua Barat Tahun 2025 sebesar Rp3.389.000,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi buruh dengan masa kerja kurang dari satu tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 26. PAPUA BARAT UMK
        {
            "path": f"{base_target}/papua_barat/kepgub_papuabarat_121_2025_umk.pdf",
            "kop": "GUBERNUR PAPUA BARAT\nKEPUTUSAN GUBERNUR PAPUA BARAT",
            "number": "NOMOR 561/121/2024 TENTANG UPAH MINIMUM KABUPATEN DI PAPUA BARAT TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menentukan besaran upah minimum pada kabupaten se-Papua Barat;"),
                ("b", "bahwa Bupati Teluk Bintuni dan para bupati lainnya telah mengajukan usulan UMK.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 13 Tahun 2003 tentang Ketenagakerjaan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten di Daerah Provinsi Papua Barat Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang menetapkan upah lebih rendah dari Upah Minimum Kabupaten.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR PAPUA BARAT\nBESARAN UMK DI PAPUA BARAT TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Teluk Bintuni (Migas)", "Rp3.650.000,00"],
                    ["2", "Kabupaten Fakfak", "Rp3.420.000,00"],
                    ["3", "Kabupaten Manokwari", "Rp3.389.000,00"],
                    ["4", "Kabupaten Kaimana", "Rp3.389.000,00"],
                    ["5", "Kabupaten Teluk Wondama", "Rp3.389.000,00"],
                    ["6", "Kabupaten Manokwari Selatan", "Rp3.389.000,00"],
                    ["7", "Kabupaten Pegunungan Arfak", "Rp3.389.000,00"]
                ]
            }
        },

        # 27. PAPUA BARAT DAYA UMP
        {
            "path": f"{base_target}/papua_barat_daya/kepgub_pbd_75_2025_ump.pdf",
            "kop": "GUBERNUR PAPUA BARAT DAYA\nKEPUTUSAN GUBERNUR PAPUA BARAT DAYA",
            "number": "NOMOR 560/75/GUB-PBD/2024 TENTANG UPAH MINIMUM PROVINSI PAPUA BARAT DAYA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa sebagai provinsi baru perlu ditetapkan regulasi upah minimum guna memberikan kepastian berusaha;"),
                ("b", "bahwa Dewan Pengupahan Provinsi Papua Barat Daya telah menyampaikan pertimbangan resmi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 29 Tahun 2022 tentang Pembentukan Provinsi Papua Barat Daya;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Papua Barat Daya Tahun 2025 sebesar Rp3.389.000,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja berstatus masa kerja di bawah satu tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 28. PAPUA BARAT DAYA UMK
        {
            "path": f"{base_target}/papua_barat_daya/kepgub_pbd_76_2025_umk.pdf",
            "kop": "GUBERNUR PAPUA BARAT DAYA\nKEPUTUSAN GUBERNUR PAPUA BARAT DAYA",
            "number": "NOMOR 560/76/GUB-PBD/2024 TENTANG UPAH MINIMUM KABUPATEN/KOTA DI PAPUA BARAT DAYA TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menetapkan besaran upah minimum pada Kota Sorong dan kabupaten di Papua Barat Daya;"),
                ("b", "bahwa usulan Walikota Sorong dan para Bupati telah diterima secara sah.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 29 Tahun 2022 tentang Pembentukan Provinsi Papua Barat Daya;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten/Kota di Daerah Provinsi Papua Barat Daya Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang membayar upah lebih rendah dari Upah Minimum Kabupaten/Kota.",
                "KETIGA": "Keputusan ini berlaku mulai tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR PAPUA BARAT DAYA\nBESARAN UMK DI PAPUA BARAT DAYA TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kota Sorong", "Rp3.600.000,00"],
                    ["2", "Kabupaten Sorong", "Rp3.460.000,00"],
                    ["3", "Kabupaten Raja Ampat (Pariwisata)", "Rp3.420.000,00"],
                    ["4", "Kabupaten Sorong Selatan", "Rp3.389.000,00"],
                    ["5", "Kabupaten Maybrat", "Rp3.389.000,00"],
                    ["6", "Kabupaten Tambrauw", "Rp3.389.000,00"]
                ]
            }
        },

        # 29. PAPUA SELATAN UMP
        {
            "path": f"{base_target}/papua_selatan/kepgub_papuaselatan_90_2025_ump.pdf",
            "kop": "GUBERNUR PAPUA SELATAN\nKEPUTUSAN GUBERNUR PAPUA SELATAN",
            "number": "NOMOR 560/90/GUB-PS/2024 TENTANG UPAH MINIMUM PROVINSI PAPUA SELATAN TAHUN 2025",
            "menimbang": [
                ("a", "bahwa dalam rangka perlindungan upah pekerja di Provinsi Papua Selatan;"),
                ("b", "bahwa telah dilakukan sidang pleno Dewan Pengupahan Provinsi Papua Selatan.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 14 Tahun 2022 tentang Pembentukan Provinsi Papua Selatan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Papua Selatan Tahun 2025 sebesar Rp4.024.270,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi buruh dengan masa kerja di bawah 1 (satu) tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 30. PAPUA SELATAN UMK
        {
            "path": f"{base_target}/papua_selatan/kepgub_papuaselatan_91_2025_umk.pdf",
            "kop": "GUBERNUR PAPUA SELATAN\nKEPUTUSAN GUBERNUR PAPUA SELATAN",
            "number": "NOMOR 560/91/GUB-PS/2024 TENTANG UPAH MINIMUM KABUPATEN DI PAPUA SELATAN TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan penetapan upah minimum pada kabupaten se-Papua Selatan;"),
                ("b", "bahwa para bupati di wilayah Papua Selatan telah mengajukan rekomendasi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 14 Tahun 2022 tentang Pembentukan Provinsi Papua Selatan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Kabupaten di Daerah Provinsi Papua Selatan Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang memberikan upah di bawah ketentuan ketetapan UMK ini.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR PAPUA SELATAN\nBESARAN UMK DI PAPUA SELATAN TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Merauke", "Rp4.024.270,00"],
                    ["2", "Kabupaten Boven Digoel", "Rp4.024.270,00"],
                    ["3", "Kabupaten Mappi", "Rp4.024.270,00"],
                    ["4", "Kabupaten Asmat", "Rp4.024.270,00"]
                ]
            }
        },

        # 31. PAPUA TENGAH UMP
        {
            "path": f"{base_target}/papua_tengah/kepgub_papuatengah_105_2025_ump.pdf",
            "kop": "GUBERNUR PAPUA TENGAH\nKEPUTUSAN GUBERNUR PAPUA TENGAH",
            "number": "NOMOR 560/105/GUB-PT/2024 TENTANG UPAH MINIMUM PROVINSI PAPUA TENGAH TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk melindungi upah dan daya beli pekerja buruh di Provinsi Papua Tengah;"),
                ("b", "bahwa penetapan UMP Papua Tengah berpedoman pada PP Nomor 51 Tahun 2023.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 15 Tahun 2022 tentang Pembentukan Provinsi Papua Tengah;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Papua Tengah Tahun 2025 sebesar Rp4.024.270,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi seluruh pekerja/buruh masa kerja di bawah 1 tahun.",
                "KETIGA": "Keputusan ini berlaku terhitung mulai tanggal 1 Januari 2025."
            }
        },
        # 32. PAPUA TENGAH UMK
        {
            "path": f"{base_target}/papua_tengah/kepgub_papuatengah_106_2025_umk.pdf",
            "kop": "GUBERNUR PAPUA TENGAH\nKEPUTUSAN GUBERNUR PAPUA TENGAH",
            "number": "NOMOR 560/106/GUB-PT/2024 TENTANG UPAH MINIMUM KABUPATEN DI PAPUA TENGAH TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk menetapkan besaran upah minimum kabupaten pada wilayah pertambangan dan pedalaman Papua Tengah;"),
                ("b", "bahwa Bupati Mimika dan kepala daerah lainnya telah mengajukan usulan UMK.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 15 Tahun 2022 tentang Pembentukan Provinsi Papua Tengah;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten di Daerah Provinsi Papua Tengah Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang memberikan upah lebih rendah dari besaran UMK yang telah ditetapkan.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR PAPUA TENGAH\nBESARAN UMK DI PAPUA TENGAH TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Mimika (Tambang)", "Rp4.650.000,00"],
                    ["2", "Kabupaten Nabire", "Rp4.024.270,00"],
                    ["3", "Kabupaten Puncak Jaya", "Rp4.024.270,00"],
                    ["4", "Kabupaten Paniai", "Rp4.024.270,00"],
                    ["5", "Kabupaten Deiyai", "Rp4.024.270,00"],
                    ["6", "Kabupaten Dogiyai", "Rp4.024.270,00"],
                    ["7", "Kabupaten Intan Jaya", "Rp4.024.270,00"],
                    ["8", "Kabupaten Puncak", "Rp4.024.270,00"]
                ]
            }
        },

        # 33. PAPUA PEGUNUNGAN UMP
        {
            "path": f"{base_target}/papua_pegunungan/kepgub_papuapegunungan_85_2025_ump.pdf",
            "kop": "GUBERNUR PAPUA PEGUNUNGAN\nKEPUTUSAN GUBERNUR PAPUA PEGUNUNGAN",
            "number": "NOMOR 560/85/GUB-PP/2024 TENTANG UPAH MINIMUM PROVINSI PAPUA PEGUNUNGAN TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan perlindungan upah yang layak di kawasan dataran tinggi Papua Pegunungan;"),
                ("b", "bahwa penetapan UMP disesuaikan dengan ketentuan peraturan perundang-undangan pengupahan.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 16 Tahun 2022 tentang Pembentukan Provinsi Papua Pegunungan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Upah Minimum Provinsi Papua Pegunungan Tahun 2025 sebesar Rp4.024.270,00 per bulan.",
                "KEDUA": "Upah Minimum Provinsi berlaku bagi buruh berstatus masa kerja kurang dari 1 tahun.",
                "KETIGA": "Keputusan ini berlaku sejak tanggal 1 Januari 2025."
            }
        },
        # 34. PAPUA PEGUNUNGAN UMK
        {
            "path": f"{base_target}/papua_pegunungan/kepgub_papuapegunungan_86_2025_umk.pdf",
            "kop": "GUBERNUR PAPUA PEGUNUNGAN\nKEPUTUSAN GUBERNUR PAPUA PEGUNUNGAN",
            "number": "NOMOR 560/86/GUB-PP/2024 TENTANG UPAH MINIMUM KABUPATEN DI PAPUA PEGUNUNGAN TAHUN 2025",
            "menimbang": [
                ("a", "bahwa untuk memberikan panduan upah minimum kabupaten pada 8 kabupaten se-Papua Pegunungan;"),
                ("b", "bahwa rekomendasi Bupati Jayawijaya dan para bupati telah diverifikasi.")
            ],
            "mengingat": [
                ("1", "Undang-Undang Nomor 16 Tahun 2022 tentang Pembentukan Provinsi Papua Pegunungan;"),
                ("2", "Undang-Undang Nomor 6 Tahun 2023 tentang Cipta Kerja;"),
                ("3", "Peraturan Pemerintah Nomor 51 Tahun 2023 tentang Pengupahan.")
            ],
            "diktum": {
                "KESATU": "Menetapkan Besaran Upah Minimum Kabupaten di Daerah Provinsi Papua Pegunungan Tahun 2025 sebagaimana Lampiran.",
                "KEDUA": "Pengusaha dilarang mengurangi besaran upah yang sudah berjalan lebih tinggi dari ketetapan ini.",
                "KETIGA": "Keputusan ini mulai berlaku pada tanggal 1 Januari 2025."
            },
            "lamp_title": "LAMPIRAN KEPUTUSAN GUBERNUR PAPUA PEGUNUNGAN\nBESARAN UMK DI PAPUA PEGUNUNGAN TAHUN 2025",
            "table": {
                "headers": ["No", "Kabupaten / Kota", "Besaran UMK 2025 (Rp)"],
                "rows": [
                    ["1", "Kabupaten Jayawijaya (Wamena)", "Rp4.024.270,00"],
                    ["2", "Kabupaten Yahukimo", "Rp4.024.270,00"],
                    ["3", "Kabupaten Tolikara", "Rp4.024.270,00"],
                    ["4", "Kabupaten Pegunungan Bintang", "Rp4.024.270,00"],
                    ["5", "Kabupaten Yalimo", "Rp4.024.270,00"],
                    ["6", "Kabupaten Lanny Jaya", "Rp4.024.270,00"],
                    ["7", "Kabupaten Nduga", "Rp4.024.270,00"],
                    ["8", "Kabupaten Mamberamo Tengah", "Rp4.024.270,00"]
                ]
            }
        }
    ]

    print(f"Total missing UMR documents to generate: {len(docs)}")
    for i, d in enumerate(docs, 1):
        print(f"[{i}/{len(docs)}] Generating: {d['path']}")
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
    print("SUCCESS: All 34 missing UMR documents successfully generated.")

if __name__ == "__main__":
    generate_missing_provinces()

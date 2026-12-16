<div align="center">

<img src="assets/satria_logo.svg" alt="Logo SATRIA" width="88">

# SATRIA

**Sistem Analitik Citra Satelit dan Machine Learning untuk Deteksi Dini serta Prioritas Intervensi Kemiskinan di 514 Kabupaten/Kota**

<sub>**S**atelit untuk **A**nalitik **T**erpadu **R**isiko & **I**ntervensi **A**ntikemiskinan</sub>

[![Buka dashboard](https://img.shields.io/badge/Buka_dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://dashboard-tim-pejuang-skripsi.streamlit.app)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Wilayah](https://img.shields.io/badge/Cakupan-514_kabupaten%2Fkota-0F2A5C)
![Lisensi](https://img.shields.io/badge/Lisensi_kode-MIT-2E7D32)

AI & Coding Dashboard Challenge · Festival & Expo Sains Data Nasional 2026 · Subtema **Sosial dan Kependudukan**<br>
**Tim Pejuang Skripsi** · Politeknik Statistika STIS

</div>

![Tab Ringkasan SATRIA](docs/img/ringkasan.jpg)

## Latar belakang

Pada Maret 2026, Indonesia masih memiliki 22,93 juta penduduk miskin (8,07%). Persentase penduduk miskin (P0) antarkabupaten/kota
berkisar dari 1,73% di Kota Denpasar hingga 43,74% di Kabupaten Intan Jaya. Angka P0 kabupaten/kota terbit setahun sekali pada
akhir November, delapan bulan setelah Susenas Maret. Akibatnya, alokasi bansos, DAK, dan program daerah sering disusun dengan
data tahun sebelumnya.

SATRIA memanfaatkan citra satelit yang terbuka dan diperbarui rutin. Cahaya malam, permukiman, akses, vegetasi, dan iklim diolah
dengan machine learning yang dapat dijelaskan untuk menjawab empat pertanyaan:

1. Seberapa akurat citra satelit, tanpa data survei kesejahteraan, memetakan P0 di 514 kabupaten/kota?
2. Dapatkah P0 kabupaten/kota diperkirakan sebelum rilis resmi, dan berapa galatnya?
3. Faktor fisik apa yang menjelaskan kemiskinan, dan apakah polanya berbeda antarwilayah?
4. Wilayah mana yang perlu diprioritaskan, dan seberapa stabil urutan prioritas tersebut?

## Temuan utama

| Pertanyaan | Hasil (diuji di luar sampel) |
|---|---|
| Akurasi peta dari satelit | R² 0,75 dan Spearman ρ 0,81 (validasi silang 10 lipatan × 3); R² 0,58 untuk provinsi yang tidak pernah dilihat model; R² 0,71 untuk *downscaling* P0 provinsi |
| Deteksi dini | Perkiraan P0 kabupaten/kota tersedia 117 hari sebelum rilis resmi, dengan galat rata-rata 0,28 poin (2025) dan 0,27 poin (2026) |
| Penjelasan | Tiga tipologi kemiskinan dari klaster nilai SHAP; 71% penduduk miskin tinggal di wilayah "terang dan terhubung" |
| Kemiskinan tersembunyi | 29 kabupaten/kota lebih miskin daripada kondisi fisiknya; 69 wilayah membentuk kantong kemiskinan (LISA), 42 di Papua |
| Penargetan anggaran | Dengan anggaran untuk 50 wilayah, memilih berdasarkan jumlah penduduk miskin menjangkau 36% penduduk miskin; memilih berdasarkan persentase hanya 8% |
| Audit model | Uji permutasi p = 0,032; stabil antarbenih (R² 0,744 ± 0,014); ensembel, kriging, dan embedding AlphaEarth hanya menambah sekitar 0,01 (maksimum 0,767) |

## Isi dashboard

Dashboard terdiri atas sembilan tab. Setiap tab termuat dalam satu layar tanpa gulir pada laptop maupun monitor, dan kartu
ditumpuk otomatis di ponsel.

| Tab | Pertanyaan yang dijawab | Fitur utama |
|---|---|---|
| **Ringkasan** | Apa masalah dan temuan utamanya? | 6 indikator kunci, peta P0 resmi / perkiraan satelit / selisih, 5 temuan, 3 rekomendasi |
| **Masalah & Data** | Mengapa penting dan data apa yang dipakai? | Urgensi, 4 pertanyaan analisis, 14 sumber data (sumber, periode, jumlah, variabel), alur kerja |
| **Peta Radar** | Di mana kemiskinan dan bagaimana perubahannya? | 9 lapisan analisis + 17 fitur satelit, animasi 2019–2026, filter provinsi, klik wilayah untuk profil |
| **Lab Model** | Seberapa andal modelnya? | Validasi 3 skenario, deteksi dini *out-of-time*, audit (permutasi, kurva belajar, kalibrasi, AlphaEarth) |
| **Mengapa Miskin?** | Faktor apa yang membentuk perkiraan? | Kepentingan fitur SHAP, *dependence plot*, pangsa penduduk miskin per tipologi |
| **Prioritas & Rekomendasi** | Wilayah mana yang didahulukan? | 6 bobot yang dapat diatur, peta dan daftar prioritas, rentang peringkat dari 5.000 simulasi, unduh CSV |
| **Simulator Kebijakan** | Aturan penargetan mana yang paling efektif? | Jumlah wilayah sasaran (k), pilihan aturan, kurva cakupan, biaya keterlambatan data |
| **Profil Wilayah** | Bagaimana kondisi satu kabupaten/kota? | Narasi otomatis dari angka terhitung, tren P0 + perkiraan + proyeksi 2027, penjelasan SHAP per wilayah |
| **Metodologi** | Bagaimana analisis dilakukan? | Metode, keterbatasan dan etika, deklarasi penggunaan AI, 15 sumber terverifikasi |

<table>
<tr>
<td><img src="docs/img/peta.jpg" alt="Tab Peta Radar"></td>
<td><img src="docs/img/lab.jpg" alt="Tab Lab Model"></td>
</tr>
<tr>
<td align="center"><sub>Peta Radar: tipologi kemiskinan dan profil wilayah</sub></td>
<td align="center"><sub>Lab Model: validasi model dari citra satelit</sub></td>
</tr>
<tr>
<td><img src="docs/img/simulator.jpg" alt="Tab Simulator Kebijakan"></td>
<td><img src="docs/img/profil.jpg" alt="Tab Profil Wilayah"></td>
</tr>
<tr>
<td align="center"><sub>Simulator Kebijakan: cakupan penduduk miskin per aturan</sub></td>
<td align="center"><sub>Profil Wilayah: narasi, tren, dan penjelasan model</sub></td>
</tr>
</table>

## Data

| Kelompok | Sumber | Periode | Jumlah |
|---|---|---|---|
| Persentase penduduk miskin (P0) | BPS, tabel 621 (kabupaten/kota dan provinsi) | Maret 2019–2026 | 514 × 8 dan 38 × 8 |
| Indikator pendukung | BPS (penduduk, P1, IKK, IPM) | 2024 | 514 |
| Cahaya malam | NOAA/EOG VIIRS DNB bulanan dan VNL tahunan | 2019–2026 | 514 × 8 |
| Akses, permukiman, tutupan lahan | Oxford MAP, EU JRC GHSL, ESA WorldCover | 2015–2025 | 514 |
| Vegetasi, suhu, hujan, NO₂ | NASA MODIS, CHIRPS, Copernicus Sentinel-5P | 2019–2026 | 514 × 8 |
| Topografi dan bobot penduduk | NASA SRTM, CIESIN GPWv4.11 | 2000, 2020 | 514 |
| Embedding satelit (uji tambahan) | Google DeepMind AlphaEarth Foundations | 2024 | 514 × 128 |

Rincian tiap berkas, variabel, dan catatan kendali mutu tersedia di [`raw/README.md`](raw/README.md). Seluruh data berupa agregat
wilayah yang terbuka dan dapat diverifikasi, tanpa data pribadi dan tanpa data sintetis.

## Metode

- **Ekstraksi fitur.** Statistik zonal di Google Earth Engine menghasilkan 21 fitur dalam enam kelompok: cahaya malam, akses,
  bentang alam, permukiman, iklim dan vegetasi, serta lokasi.
- **Peta dari satelit.** Ridge, Random Forest, LightGBM, dan ensembel diuji pada tiga skenario: *leave-one-province-out*,
  validasi silang acak 10 × 3, dan *downscaling* P0 provinsi. Ketidakpastian dinyatakan dengan interval konformal 90%.
- **Deteksi dini.** Uji *out-of-time* (latih hingga t−1, uji 2025 dan 2026) membandingkan persistensi, estimator rasio-provinsi,
  dan koreksi LightGBM. Interval memakai konformal Mondrian per pulau.
- **Penjelasan.** TreeSHAP, klaster k-means pada vektor SHAP untuk tipologi, residual terstandar untuk kemiskinan tersembunyi,
  serta Moran's I dan LISA untuk pola spasial.
- **Prioritas.** Indeks multikriteria enam komponen dengan 5.000 simulasi bobot Dirichlet untuk menguji ketahanan peringkat.
- **Audit.** Uji permutasi, stabilitas 10 benih acak, kurva belajar, kalibrasi per desil, *leave-one-island-out*, dan uji
  embedding AlphaEarth dengan *stacking* bersarang.

## Struktur repositori

```
├── app.py                  Aplikasi Streamlit (hanya membaca folder data/)
├── satria/                 Modul dashboard: tema, peta, dan satu berkas per tab
├── data/                   Hasil olahan pipeline (Parquet/JSON) yang dibaca dashboard
├── raw/                    Data mentah: P0 BPS dan hasil ekstraksi Google Earth Engine
├── pipeline/               p01 integrasi → p02 model satelit → p03 deteksi dini → p05 tipologi → p04 prioritas → p06 audit → p07 AlphaEarth
├── gee/                    Skrip Google Earth Engine untuk ekstraksi fitur dan embedding
├── static/                 Batas wilayah 514 kabupaten/kota dan 38 provinsi (GeoJSON)
├── assets/                 Logo
├── docs/                   Ringkasan proyek (PDF) dan tangkapan layar
└── tools/                  Uji tampilan satu layar dan perekam video demo
```

## Menjalankan secara lokal

```bash
git clone https://github.com/nabhanathaa/dashboard-tim-pejuang-skripsi.git
cd dashboard-tim-pejuang-skripsi
pip install -r requirements.txt
streamlit run app.py
```

Untuk mengulang seluruh analisis dari data mentah (sekitar 5 menit; hasil identik karena benih acak tetap 2026):

```bash
pip install -r requirements-pipeline.txt
cd pipeline
python p01_dataset.py && python p02_satelit.py && python p03_nowcast.py && python p05_tipologi.py \
  && python p04_prioritas.py && python p06_audit.py && python p07_alphaearth.py
```

## Keterbatasan

- Citra satelit melengkapi survei, bukan menggantikannya. P0 resmi BPS tetap menjadi rujukan.
- Hubungan yang ditemukan bersifat asosiatif, bukan kausal. Rekomendasi tetap memerlukan uji kebijakan.
- P0 kabupaten/kota adalah estimasi survei yang memiliki galat sampling, terutama di wilayah berpenduduk kecil.
- Data VIIRS bulanan 2026 baru tersedia Januari–September.

Penjelasan lengkap, termasuk deklarasi penggunaan AI sesuai ketentuan lomba, tersedia di tab **Metodologi** dan
[ringkasan proyek](docs/RINGKASAN_PejuangSkripsi_PolstatSTIS.pdf).

## Tim

| Nama | NIM | Peran |
|---|---|---|
| Nabhan Athallah | 222313272 | Ketua tim |
| Maulidia Destariani | 222313201 | Anggota tim |

Program Studi Komputasi Statistik, Politeknik Statistika STIS, Jakarta.

## Lisensi

Kode dirilis dengan lisensi [MIT](LICENSE). Data mengikuti ketentuan masing-masing penyedia (BPS, NOAA/EOG, NASA, ESA, EU JRC,
Oxford MAP, UCSB-CHG, Copernicus, CIESIN, Google DeepMind, dan geoBoundaries).

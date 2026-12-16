# SATRIA — Membaca Kemiskinan 514 Kabupaten/Kota dari Luar Angkasa

**S**atelit untuk **A**nalitik **T**erpadu **R**isiko & **I**ntervensi **A**ntikemiskinan

AI & Coding Dashboard Challenge · Festival & Expo Sains Data Nasional 2026 (UIN Raden Intan Lampung)
Tema: *Data for Better Future: From Data to Insight, From Insight to Solution* · Subtema: **Sosial dan Kependudukan**
**Tim Pejuang Skripsi** — Nabhan Athallah (ketua) & Maulidia Destariani · Politeknik Statistika STIS

---

## Masalah
Angka kemiskinan kab/kota (P0) hanya terbit setahun sekali dan baru dirilis ±8 bulan setelah survei Maret, padahal anggaran
bansos, DAK, dan program daerah harus disusun lebih awal. SATRIA memakai citra satelit terbuka dan machine learning yang dapat
dijelaskan untuk (1) memetakan kemiskinan, (2) mendeteksinya lebih dini, (3) menjelaskan penyebabnya, dan (4) memprioritaskan
intervensi.

## Hasil utama (data nyata, diuji out-of-sample)
| Pertanyaan | Hasil |
|---|---|
| Seberapa akurat satelit memetakan P0? | R² 0,75 · Spearman ρ 0,81 (validasi silang 10×3); R² 0,58 untuk provinsi yang sama sekali tak terlihat; R² 0,71 untuk *downscaling* P0 provinsi |
| Bisakah P0 kab/kota diketahui lebih awal? | Nowcast 117 hari sebelum rilis resmi: MAE 0,28 poin (2025) & 0,27 poin (2026) |
| Mengapa miskin? | 3 "wajah kemiskinan" dari klaster SHAP; 71% orang miskin justru tinggal di wilayah "terang & terhubung" |
| Di mana prioritasnya? | Indeks multikriteria interaktif + 5.000 simulasi bobot; 29 wilayah "kemiskinan tersembunyi" |
| Penargetan anggaran? | Untuk 50 kab/kota: aturan *jumlah* orang miskin menjangkau 36% orang miskin, aturan *persentase* hanya 8% |
| Bisakah akurasi dinaikkan? | Audit: uji permutasi p = 0,032; plafon derau survei R² ≈ 0,997; tuning, ensembel, kriging, dan foundation model AlphaEarth (64 dim.) hanya ±0,01 (maks. 0,767) |

## Dashboard: 9 tab, masing-masing satu layar penuh tanpa gulir
Ringkasan · Masalah & Data · Peta Radar · Lab Model (validasi, deteksi dini, audit) · Mengapa Miskin? · Prioritas & Rekomendasi ·
Simulator Kebijakan · Profil Wilayah · Metodologi. Ukuran huruf & kartu menyesuaikan tinggi layar (rem berbasis viewport), sehingga
setiap tab pas di layar laptop 1280×720 hingga monitor 1920×1080; di ponsel kartu ditumpuk dan dapat digulir.

## Struktur
```
app.py                      # aplikasi Streamlit (hanya membaca data/)
satria/                     # modul dashboard: core, style, peta, t1–t9 (satu berkas per tab)
data/                       # keluaran pipeline (parquet/json) — dibaca dashboard
static/                     # GeoJSON 514 kab/kota & 38 provinsi (disajikan statis)
assets/                     # logo
pipeline/                   # p01 integrasi → p02 peta satelit → p03 deteksi dini → p05 tipologi → p04 prioritas
                            # → p06 audit → p07 uji foundation model AlphaEarth
gee/satria_gee_fitur_satelit.js   # skrip Google Earth Engine (ekstraksi fitur satelit)
gee/satria_gee_alphaearth.js      # skrip GEE embedding AlphaEarth 2024 (64 dimensi, 2 agregasi)
raw/                        # data mentah: P0 BPS 2019–2026, CSV hasil GEE, data UAS Visdat
tools/ukur.py               # uji "satu layar tanpa gulir" di beberapa ukuran layar (Playwright)
tools/video/                # perekam video demo otomatis (kursor & efek klik), perakit MP4, naskah voice-over
```

## Menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```
Mengulang analisis dari awal (±4 menit, hasil identik karena benih acak tetap = 2026):
```bash
pip install lightgbm shap scikit-learn libpysal esda scipy
cd pipeline && python p01_dataset.py && python p02_satelit.py && python p03_nowcast.py && python p05_tipologi.py && python p04_prioritas.py \
  && python p06_audit.py && python p07_alphaearth.py
```

## Deploy (Streamlit Community Cloud)
1. Repositori: https://github.com/nabhanathaa/dashboard-tim-pejuang-skripsi (publik).
2. Buka https://share.streamlit.io → **Create app** → pilih repo, branch `main`, berkas utama `app.py`.
3. **Advanced settings → Python 3.12**, custom subdomain `dashboard-tim-pejuang-skripsi` → Deploy. Tautan dapat dibuka juri tanpa login.
4. Agar tidak "tertidur" sebelum pengumuman (22 Des 2026), buka tautan minimal sekali sehari.

## Sumber data
BPS (P0 kab/kota & provinsi 2019–2026, tabel 621; indikator kab/kota 2024) · NOAA/EOG VIIRS DNB · Oxford MAP Accessibility 2015 ·
EU JRC GHSL · ESA WorldCover · MODIS (NDVI, LST) · CHIRPS · Copernicus Sentinel-5P · NASA SRTM · CIESIN GPWv4.11 · geoBoundaries ·
Google DeepMind AlphaEarth Foundations Satellite Embedding V1 (uji tambahan).
Semua terbuka & dapat diverifikasi; tidak ada data pribadi maupun data sintetis.

## AI Assistance Disclosure
| Tools AI | Tujuan | Bagian |
|---|---|---|
| Claude (Anthropic) | Brainstorming rancangan analisis, penulisan & debugging kode, perbaikan bahasa, skrip perekam video demo | Kode pipeline & dashboard, teks, video |
| — | "Asisten SATRIA" di dashboard adalah narasi **berbasis aturan** dari angka terhitung, bukan model bahasa | Tab Profil Wilayah |

AI tidak dipakai untuk membuat data, hasil analisis, atau referensi.

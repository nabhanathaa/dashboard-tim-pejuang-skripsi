# Dataset SATRIA

Folder ini menyimpan seluruh data mentah yang dipakai dashboard SATRIA. Unit analisis adalah 514 kabupaten/kota di Indonesia
dengan kode wilayah BPS (`kode_bps`) sebagai kunci penggabung. Semua data bersifat agregat wilayah dan terbuka, tanpa data
pribadi dan tanpa data sintetis. Hasil olahan untuk dashboard tersimpan di folder `data/` dan dapat dibuat ulang dengan skrip
di folder `pipeline/`.

## Data kemiskinan (BPS)

| Berkas | Sumber | Periode | Jumlah | Variabel utama |
|---|---|---|---|---|
| `p0_kabkota_2019_2026.csv` | BPS, tabel 621 *Persentase Penduduk Miskin (P0) Menurut Kabupaten/Kota* (diperbarui 30 Nov 2026) | Maret 2019–2026 | 514 baris × 8 tahun | `p0_2019` … `p0_2026` (%) |
| `p0_provinsi_2019_2026.csv` | BPS, tabel yang sama (baris provinsi) | Maret 2019–2026 | 38 baris × 8 tahun | `p0_2019` … `p0_2026` (%) |
| `p0_bps_2019_2026.txt` | Salinan mentah tabel BPS sebelum dibersihkan (untuk pemeriksaan ulang) | Maret 2019–2026 | 552 baris | nama wilayah dan P0 per tahun |
| `uas/kabkota_analisis.csv` | BPS 2024 (penduduk, IKK, IPM, P1, P2, PDRB), diolah pada proyek UAS Visualisasi Data | 2024 | 514 baris | indikator pendukung untuk indeks prioritas |

Tautan sumber: https://www.bps.go.id/id/statistics-table/2/NjIxIzI=

## Data citra satelit (Google Earth Engine)

Fitur dihitung dengan statistik zonal per poligon kab/kota. Skrip ekstraksi ada di `gee/satria_gee_fitur_satelit.js` dan
`gee/satria_gee_alphaearth.js`.

| Berkas | Sumber | Periode | Jumlah | Variabel utama |
|---|---|---|---|---|
| `gee/satria_statis_514.csv` | NASA SRTM; EU JRC GHSL GHS-BUILT-S; ESA WorldCover v200; Oxford MAP *Accessibility to Cities* | 2000–2025 | 514 baris | elevasi, lereng, luas terbangun 2020 & 2025, tutupan lahan, waktu tempuh ke kota (tertimbang penduduk) |
| `gee/satria_panel_2019_2026.csv` | NASA MODIS (NDVI, suhu permukaan); CHIRPS (curah hujan); Sentinel-5P (NO₂) | 2019–2026 | 4.112 baris (514 × 8) | `ndvi`, `lst_siang`, `hujan_mm`, `no2_umol` |
| `gee/satria_viirs_bulanan.csv` | NOAA/EOG VIIRS DNB bulanan (VCMSLCFG) | 2019–2026 (2026: Jan–Sep) | 4.112 baris | jumlah & rata-rata radiansi cahaya malam, porsi area menyala |
| `gee/satria_ae_rata_2024.csv` | Google DeepMind AlphaEarth Foundations, Satellite Embedding V1 | 2024 | 514 baris × 64 dimensi | embedding rata-rata luas (`A00`–`A63`) |
| `gee/satria_ae_penduduk_2024.csv` | Google DeepMind AlphaEarth Foundations, Satellite Embedding V1 (pembobot CIESIN GPWv4.11) | 2024 | 514 baris × 64 dimensi | embedding tertimbang penduduk (`P00`–`P63`) |

Cahaya malam tahunan (NOAA/EOG VNL V2.1/V2.2, 2020 dan 2024) ikut tersimpan di `uas/kabkota_analisis.csv`.

## Catatan kendali mutu

- Fitur deforestasi Hansen (`hutan_2000`, `loss_*`) tidak dipakai di model karena luas hutan hilang melebihi luas hutan awal di
  beberapa wilayah (artefak resampling).
- Nilai GHSL dikoreksi satuannya menjadi persen luas wilayah.
- NDVI dan suhu permukaan yang kosong (Kepulauan Seribu) diisi median.
- Dua wilayah berganti nama di tabel BPS: Mamuju Utara = Pasangkayu; Maluku Tenggara Barat = Kepulauan Tanimbar.

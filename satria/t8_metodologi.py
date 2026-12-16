# -*- coding: utf-8 -*-
"""Tab 8 — Metodologi, sumber, keterbatasan, etika & AI Assistance Disclosure."""
import streamlit as st

from .core import NASIONAL, angka, kepala
from .style import tinggi

SUMBER = [
    ("BPS — Persentase Penduduk Miskin (P0) Menurut Kabupaten/Kota, 2019–2026", "https://www.bps.go.id/id/statistics-table/2/NjIxIzI=/persentase-penduduk-miskin--p0--menurut-kabupaten-kota--persen-.html"),
    ("BPS — Data dan Informasi Kemiskinan Kabupaten/Kota 2024 & 2025", "https://www.bps.go.id/id/publication/2025/11/28/f7534097ff9c717e794cd6e1"),
    ("BPS — Berita Resmi Statistik: Persentase penduduk miskin Maret 2026 (5 Agustus 2026)", "https://www.bps.go.id/id/pressrelease/2026/08/05/2594"),
    ("BPS — Jumlah penduduk, IKK, IPM kab/kota 2024 (diolah dalam proyek UAS Visdat)", "https://www.bps.go.id"),
    ("NOAA/EOG VIIRS DNB Monthly (VCMSLCFG) & Annual VNL V2.1/V2.2", "https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_MONTHLY_V1_VCMSLCFG"),
    ("Weiss et al. (2018) Accessibility to cities 2015 — Oxford MAP", "https://developers.google.com/earth-engine/datasets/catalog/Oxford_MAP_accessibility_to_cities_2015_v1_0"),
    ("EU JRC GHS-BUILT-S R2023A", "https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_S"),
    ("ESA WorldCover 10 m v200 (2021)", "https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200"),
    ("MODIS MOD13A2 NDVI & MOD11A2 LST (Collection 6.1)", "https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13A2"),
    ("CHIRPS Daily (UCSB-CHG)", "https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY"),
    ("Copernicus Sentinel-5P OFFL L3 NO₂", "https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S5P_OFFL_L3_NO2"),
    ("NASA SRTM 30 m · CIESIN GPWv4.11 · geoBoundaries IDN ADM2", "https://www.geoboundaries.org"),
    ("Google DeepMind — AlphaEarth Foundations Satellite Embedding V1 (2024)", "https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL"),
    ("Jean dkk. (2016) Combining satellite imagery and machine learning to predict poverty, Science 353", "https://doi.org/10.1126/science.aaf7894"),
    ("Yeh dkk. (2020) Using publicly available satellite imagery and deep learning to understand economic well-being in Africa, Nat. Commun. 11", "https://doi.org/10.1038/s41467-020-16185-w"),
]
AI = [
    ("Claude (Anthropic)", "Brainstorming rancangan analisis, penulisan & debugging kode Python/Streamlit/GEE, perbaikan bahasa narasi",
     "Kode pipeline & dashboard, teks penjelasan, skrip perekam video demo"),
    ("Tidak ada AI generatif di dalam dashboard", "'Asisten SATRIA' adalah narasi berbasis aturan (template) dari angka terhitung — bukan model bahasa",
     "Tab Profil Wilayah"),
    ("Model machine learning (LightGBM, Random Forest, SHAP)", "Analisis data: prediksi, interval, penjelasan — bagian dari metode, dilatih pada data nyata",
     "Lab Model, Mengapa Miskin?, Peta"),
]


def render(c):
    MA, MB = c["MA"], c["MB"]
    tinggi({"t_x_met": "var(--B)", "t_x_lim": "var(--B)", "t_x_src": "var(--B)"})
    A, B, C = st.columns([1.15, 1, 1])
    with A, st.container(key="t_x_met"):
        kepala("Metode", chips=("REPRODUSIBEL",))
        st.html(f"""<div class='txt sm'>
<p><b>1. Ekstraksi fitur satelit.</b> Statistik zonal di Google Earth Engine untuk 514 poligon kab/kota: rata-rata (atau rata-rata
tertimbang penduduk untuk aksesibilitas) pada skala asli sensor. Total {MA['n_fitur']} fitur dalam 6 kelompok: cahaya malam, akses,
bentang alam, permukiman, iklim & vegetasi, lokasi. <b>Tidak ada variabel kesejahteraan hasil survei</b> di dalam model; penduduk
(proyeksi) hanya dipakai sebagai pembagi per kapita.</p>
<p><b>2. Kendali mutu data.</b> Kami menemukan &amp; membuang fitur deforestasi Hansen (artefak resampling: luas hilang &gt; luas hutan),
mengoreksi satuan GHSL, dan memilih cahaya malam tahunan VNL (derau sudah disaring) karena deret bulanan memiliki derau latar yang
menumpuk di wilayah luas (korelasi 0,68 dengan produk tahunan).</p>
<p><b>3. Peta dari satelit (Track A).</b> Ridge (log), Random Forest, LightGBM, dan ensembel. Validasi: (A) leave-one-province-out 38 lipatan;
(B) K-fold acak 10×3; (C) downscaling dengan P0 provinsi. Metrik: MAE, RMSE, R², Spearman ρ, ketepatan kuintil termiskin.
Ketidakpastian: interval konformal split 90% pada residual log (multiplikatif).</p>
<p><b>4. Deteksi dini (Track B).</b> Uji out-of-time: latih ≤ t−1, uji t ∈ {{2025, 2026}}. Pembanding: persistensi, estimator sintetis
rasio-provinsi, LightGBM koreksi ± fitur perubahan satelit; horizon H1 (tanpa info provinsi) untuk proyeksi 2027. Interval: konformal
Mondrian per pulau dari uji bergulir 2022–(t−1).</p>
<p><b>5. Penjelasan.</b> TreeSHAP pada LightGBM final; klaster k-means (k = 3) pada vektor SHAP → tipologi; residual out-of-fold
→ kemiskinan tersembunyi (|z| &gt; 1,5); Moran's I global &amp; LISA (KNN k = 6, 999 permutasi).</p>
<p><b>6. Prioritas.</b> Skor = Σ bobot × peringkat persentil (6 komponen); ketahanan: 5.000 set bobot Dirichlet(40·w) → peluang
masuk 50 besar &amp; rentang peringkat 5–95%.</p>
<p><b>7. Audit.</b> Uji permutasi (30×), stabilitas 10 benih, kurva belajar, kalibrasi desil, leave-one-island-out, plafon derau
survei, dan uji foundation model AlphaEarth (stacking bersarang tanpa kebocoran).</p></div>""")
    with B, st.container(key="t_x_lim"):
        kepala("Keterbatasan & etika", chips=("INTEGRITAS",))
        st.html(f"""<div class='txt sm'><ul>
<li><b>Satelit melengkapi, bukan menggantikan survei.</b> P0 resmi BPS tetap rujukan; SATRIA memberi sinyal lebih awal dan peta pengisi celah.</li>
<li><b>Hubungan bersifat asosiatif, bukan kausal.</b> SHAP menjelaskan model, bukan sebab-akibat; rekomendasi perlu uji kebijakan.</li>
<li><b>P0 kab/kota adalah estimasi survei</b> dengan galat sampling — sebagian "galat" model sebenarnya derau survei, terutama di wilayah kecil.</li>
<li><b>Data 2026 parsial:</b> VIIRS bulanan hanya Jan–Sep; aset akses faskes Oxford 2019 rusak di GEE → dipakai akses ke kota (2015).</li>
<li><b>Pemekaran Papua 2022:</b> P0 provinsi induk dipakai sebelum 2024.</li>
<li><b>Tanpa data pribadi & tanpa data sintetis:</b> seluruh data agregat wilayah, terbuka, dan dapat diverifikasi.</li></ul></div>""")
        kepala("AI Assistance Disclosure", chips=("WAJIB",))
        rows = "".join(f"<tr><td>{i}</td><td><b>{a}</b></td><td>{b}</td><td>{c_}</td></tr>" for i, (a, b, c_) in enumerate(AI, 1))
        st.html(f"<table class='tbl sm'><tr><th>No</th><th>Tools AI</th><th>Tujuan penggunaan</th><th>Bagian karya</th></tr>{rows}</table>"
                "<div class='src'>AI tidak dipakai untuk membuat data, hasil analisis, maupun referensi. Semua angka dapat ditelusuri ke kode & sumber.</div>")
    with C, st.container(key="t_x_src"):
        kepala("Sumber data & rujukan", chips=("TERVERIFIKASI",))
        st.html("<div class='txt sm'><ol>" + "".join(f"<li><a href='{u}' target='_blank'>{t}</a></li>" for t, u in SUMBER) + "</ol></div>")
        kepala("Reproduksi", chips=("KODE",))
        st.html("""<div class='txt sm'><ol>
<li><code>gee/*.js</code> → CSV fitur satelit &amp; embedding</li>
<li><code>pipeline/p01</code>…<code>p03</code> → data, peta satelit, nowcast</li>
<li><code>p05</code>, <code>p04</code> → tipologi &amp; prioritas</li>
<li><code>p06</code>, <code>p07</code> → audit &amp; uji AlphaEarth</li>
<li><code>streamlit run app.py</code> — benih acak tetap 2026</li></ol></div>""")

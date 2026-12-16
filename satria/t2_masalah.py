# -*- coding: utf-8 -*-
"""Tab 2 — Masalah & Data: konteks, urgensi, pertanyaan analisis, dataset (sumber/periode/jumlah/variabel), alur kerja."""
import pandas as pd
import streamlit as st

from .core import NASIONAL, angka, kepala, sumber
from .style import tinggi

DATASET = [
    # (nama, sumber, periode, jumlah, variabel & peran, keterangan lengkap untuk tooltip)
    ("P0 kab/kota", "BPS · tabel 621", "Mar 2019–2026", "514 × 8", "P0 (%) — target & kebenaran uji",
     "Persentase penduduk miskin kab/kota, bps.go.id/id/statistics-table/2/NjIxIzI= (diperbarui 30 Nov 2026)"),
    ("P0 provinsi", "BPS · tabel 621", "Mar 2019–2026", "38 × 8", "P0 provinsi — dasar deteksi dini",
     "Baris provinsi tabel 621; rilis nasional 5 Agustus 2026"),
    ("Indikator pendukung", "BPS", "2024", "514", "P1, penduduk, IKK, IPM — indeks prioritas",
     "Bukan input model satelit; dipakai untuk prioritas & profil"),
    ("Cahaya malam bulanan", "NOAA/EOG · VIIRS DNB", "2019–2026", "514 × 8", "Δ radiance — sinyal nowcast",
     "VCMSLCFG via Google Earth Engine, statistik zonal per kab/kota"),
    ("Cahaya malam tahunan", "NOAA/EOG · VIIRS VNL V2", "2020 · 2024", "514 × 2", "radiance/kapita, % menyala",
     "VNL V2.1/V2.2 malam bebas awan (data UAS Visdat)"),
    ("Aksesibilitas ke kota", "Oxford MAP · 1 km", "2015", "514", "menit tempuh tertimbang penduduk",
     "Oxford/MAP/accessibility_to_cities_2015_v1_0"),
    ("Kawasan terbangun", "EU JRC · GHSL", "2020 · 2025", "514", "% terbangun, pertumbuhan", "GHS-BUILT-S R2023A, 100 m"),
    ("Tutupan lahan", "ESA WorldCover · 10 m", "2021", "514", "% hutan, pertanian, lahan basah", "ESA WorldCover v200"),
    ("Vegetasi & suhu", "NASA MODIS", "2019–2026", "514 × 8", "NDVI, suhu permukaan", "MOD13A2 (NDVI) & MOD11A2 (LST), 1 km"),
    ("Curah hujan", "UCSB-CHG · CHIRPS", "2019–2026", "514 × 8", "mm/tahun", "CHIRPS harian 5 km, disetahunkan"),
    ("NO₂ troposfer", "ESA · Sentinel-5P", "2019–2026", "514 × 8", "µmol/m² — aktivitas industri", "TROPOMI L3 NO2 offline"),
    ("Topografi & penduduk", "NASA SRTM · CIESIN GPW", "2000 · 2020", "514", "elevasi, lereng, bobot penduduk",
     "SRTM 30 m & GPWv4.11 1 km (pembobot zonal)"),
    ("Embedding AlphaEarth", "Google DeepMind", "2024", "514 × 128", "64 dimensi × 2 agregasi — uji tambahan",
     "GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL, 10 m: rata-rata luas & tertimbang penduduk"),
    ("Batas wilayah", "geoBoundaries ADM2", "2020", "514", "poligon & kode BPS", "BPS–OCHA, disederhanakan untuk peta web"),
]


def render(c):
    D, MA = c["D"], c["MA"]
    tinggi({"t_m_mas": "var(--B)", "t_m_dat": "calc(var(--B) * .66 - 0.3125rem)", "t_m_alur": "calc(var(--B) * .34 - 0.3125rem)"})
    L, R = st.columns([1, 1.45])
    with L, st.container(key="t_m_mas"):
        kepala("Permasalahan", chips=("KONTEKS & URGENSI",))
        naik = D[D.p0_2026 > D.p0_2025]
        tambah = float(((naik.p0_2026 - naik.p0_2025) / 100 * naik.penduduk_2024).sum())
        rentang = f"{angka(D.p0_2026.min())}% ({D.nsmallest(1, 'p0_2026').nama_pendek.iloc[0]}) hingga " \
                  f"{angka(D.p0_2026.max())}% ({D.nlargest(1, 'p0_2026').nama_pendek.iloc[0]})"
        st.html(f"""<div class='txt'>
<p>Pada Maret 2026 masih ada <b>{angka(NASIONAL['miskin_juta_2026'])} juta</b> penduduk miskin (<b>{angka(NASIONAL['p0_maret_2026'])}%</b>).
Ketimpangannya ekstrem: P0 kabupaten/kota berkisar <b>{rentang}</b> — rata-rata nasional menyembunyikan kantong-kantong yang tertinggal.</p>
<div class='callout red'><b>Masalah inti — data datang terlambat dan jarang.</b> Angka kemiskinan kab/kota hanya terbit
<b>setahun sekali</b> dan baru dirilis <b>8 bulan</b> setelah survei Maret (rilis {NASIONAL['rilis_kab']}). Sementara itu
anggaran bansos, DAK, dan program daerah sudah harus disusun. Di wilayah terpencil, survei rumah tangga juga mahal dan
sampelnya kecil sehingga perkiraannya kurang presisi.</div>
<p style='margin-top:.5rem'><b>Mengapa mendesak?</b> {len(naik)} kab/kota justru mengalami <b>kenaikan</b> P0 dari 2025 ke 2026
(±{angka(tambah / 1e3, 0)} ribu orang miskin tambahan) — perubahan yang tidak terlihat bila kebijakan bersandar pada data tahun lalu.
{int((D.p0_2026 >= 20).sum())} kab/kota masih ber-P0 ≥ 20%, dan {int((D.lisa == 'Kantong miskin (HH)').sum())} membentuk kantong miskin yang berdampingan.</p>
<p><b>Peluang:</b> satelit memotret seluruh Indonesia setiap hari secara gratis. Cahaya malam, akses jalan,
permukiman, lahan, dan iklim meninggalkan "jejak" kesejahteraan yang dapat dibaca dengan <b>machine learning</b>.</p>
</div>""")
        kepala("Tujuan — pertanyaan analisis", chips=("TUJUAN",))
        st.html("""<div class='txt'><ol>
<li><b>Seberapa akurat</b> citra satelit (tanpa data survei) memetakan tingkat kemiskinan 514 kab/kota — diuji pada provinsi yang tidak pernah dilihat model?</li>
<li><b>Bisakah P0 kab/kota diketahui lebih awal</b> dari rilis resmi — dan seberapa besar galatnya bila diuji jujur pada 2025 dan 2026?</li>
<li><b>Mengapa</b> sebuah wilayah miskin? Faktor fisik apa yang paling berpengaruh, dan apakah "wajah kemiskinan" berbeda antarwilayah?</li>
<li><b>Di mana</b> intervensi harus diprioritaskan, dan seberapa stabil prioritas itu terhadap perbedaan sudut pandang (bobot)?</li></ol></div>""")
        st.html("""<div class='callout teal'><b>Kesesuaian tema:</b> <i>Data for Better Future — From Data to Insight, From Insight to
Solution.</i> Data satelit &amp; BPS → insight (peta, penyebab, deteksi dini) → solusi (prioritas wilayah + paket intervensi per tipologi).</div>""")
    with R:
        with st.container(key="t_m_dat"):
            gee = MA["gee"]
            kepala("Dataset", "Semua data terbuka & dapat diverifikasi; fitur satelit = statistik zonal per kab/kota di Google Earth Engine.",
                   chips=("SUMBER · PERIODE · JUMLAH",))
            rows = "".join(
                f"<tr title='{t}'><td><b>{a}</b></td><td class='mut'>{b}</td><td>{p}</td><td class='n'>{n}</td><td>{v}</td></tr>"
                for a, b, p, n, v, t in DATASET)
            st.html(f"<table class='tbl one'><tr><th>Data</th><th>Sumber</th><th>Periode</th><th class='n'>Jumlah</th>"
                    f"<th>Variabel utama · peran</th></tr>{rows}</table>"
                    f"<div class='src' style='margin-top:.3rem'>Total: 514 kab/kota · panel P0 4.112 observasi · {MA['n_fitur']} fitur satelit "
                    f"+ 128 dimensi embedding · arahkan kursor ke baris untuk detail sumber.</div>")
        with st.container(key="t_m_alur"):
            kepala("Alur kerja: dari piksel ke kebijakan", chips=("PIPELINE",))
            st.html(f"""<div class='flow'>
<div class='st'><div class='k'>1 · DATA</div><b>Piksel → wilayah</b><span>Statistik zonal {MA['n_fitur']} fitur satelit/geospasial per kab/kota di Google Earth Engine; P0 BPS 2019–2026.</span></div>
<div class='st'><div class='k'>2 · MODEL</div><b>Peta dari satelit</b><span>Ridge, Random Forest, LightGBM, ensembel; validasi <i>leave-one-province-out</i> (38 lipatan); interval konformal 90%.</span></div>
<div class='st'><div class='k'>3 · DETEKSI DINI</div><b>Nowcast & forecast</b><span>Estimator sintetis rasio-provinsi + koreksi ML; uji <i>out-of-time</i> 2025 & 2026.</span></div>
<div class='st'><div class='k'>4 · PENJELASAN</div><b>XAI</b><span>SHAP per wilayah → klaster "wajah kemiskinan"; residual → kemiskinan tersembunyi; Moran's I & LISA.</span></div>
<div class='st'><div class='k'>5 · SOLUSI</div><b>Prioritas</b><span>Indeks multikriteria berbobot + 5.000 simulasi bobot; rekomendasi per tipologi; narasi otomatis per wilayah.</span></div>
</div>""")
            sumber("Seluruh kode pipeline (Python & GEE JavaScript) dan data terolah tersedia di repositori proyek.")

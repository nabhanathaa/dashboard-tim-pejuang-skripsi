# -*- coding: utf-8 -*-
"""
SATRIA — Satelit untuk Analitik Terpadu Risiko & Intervensi Antikemiskinan
AI & Coding Dashboard Challenge · Festival & Expo Sains Data Nasional 2026 · Subtema: Sosial dan Kependudukan
Tim Pejuang Skripsi — Politeknik Statistika STIS

Jalankan:  streamlit run app.py
Data     :  data/*.parquet & *.json dihasilkan pipeline/ (p01–p05) — dashboard hanya MEMBACA, tidak melatih ulang.
"""
import streamlit as st

from satria.core import PULAU, ROOT, b64, muat, pilih

st.set_page_config(page_title="SATRIA · Sistem Analitik Citra Satelit untuk Deteksi Dini dan Prioritas Intervensi Kemiskinan", page_icon=str(ROOT / "assets" / "satria_logo.svg"),
                   layout="wide", initial_sidebar_state="collapsed")

from satria import (style, t1_ringkasan, t2_masalah, t3_peta, t4_lab, t5_xai, t6_prioritas, t7_profil,  # noqa: E402
                    t8_metodologi, t9_simulator)

style.pasang_css()
D, L, NC, SH, XF, MA, MB, MP, TIP = muat()

HAL = {
    "Ringkasan": (":material/space_dashboard:", t1_ringkasan),
    "Masalah & Data": (":material/help_center:", t2_masalah),
    "Peta Radar": (":material/satellite_alt:", t3_peta),
    "Lab Model": (":material/science:", t4_lab),
    "Mengapa Miskin?": (":material/psychology:", t5_xai),
    "Prioritas & Rekomendasi": (":material/flag:", t6_prioritas),
    "Simulator Kebijakan": (":material/tune:", t9_simulator),
    "Profil Wilayah": (":material/travel_explore:", t7_profil),
    "Metodologi": (":material/menu_book:", t8_metodologi),
}

with st.container(key="hdr"):
    a, b = st.columns([3.35, 1], vertical_alignment="center")
    a.html(f"""<div class='brand'><img class='logo' src='data:image/svg+xml;base64,{b64("assets/satria_logo.svg")}' alt='Logo SATRIA'>
      <div><div class='eyebrow'>AI &amp; Coding Dashboard Challenge 2026 · Sosial dan Kependudukan</div>
      <div class='ttl' title='SATRIA: Sistem Analitik Citra Satelit dan Machine Learning untuk Deteksi Dini serta Prioritas Intervensi Kemiskinan di 514 Kabupaten/Kota'>SATRIA <span>·</span> <em>Sistem Analitik Citra Satelit dan Machine Learning untuk Deteksi Dini serta Prioritas Intervensi Kemiskinan di 514 Kabupaten/Kota</em></div>
      <div class='sub'><b>S</b>atelit untuk <b>A</b>nalitik <b>T</b>erpadu <b>R</b>isiko &amp; <b>I</b>ntervensi <b>A</b>ntikemiskinan
      · membaca kemiskinan dari luar angkasa</div></div></div>""")
    b.html(f"""<div class='ident'><div><div class='nm'>Tim Pejuang Skripsi</div>
      <div class='nim'>Nabhan Athallah · 222313272</div><div class='nim'>Maulidia Destariani · 222313201</div>
      <div class='kp'>Politeknik Statistika STIS</div></div><img src='data:image/png;base64,{b64("assets/logo_stis_128.png")}' alt='Logo Politeknik Statistika STIS'></div>""")
    n1, n2 = st.columns([4.2, 1], vertical_alignment="center")
    with n1:
        hal = pilih(st, "Navigasi", list(HAL), "Ringkasan", "hal", label_visibility="collapsed",
                    format_func=lambda h: f"{HAL[h][0]} {h}")
    with n2:
        p = st.selectbox("Filter pulau", ["Semua pulau"] + PULAU, key="pulau", label_visibility="collapsed",
                         help="Filter global: berlaku di Ringkasan, Peta Radar, Lab Model, Mengapa Miskin?, dan Prioritas.")

pulau_sel = PULAU if p == "Semua pulau" else [p]
ctx = dict(D=D, F=D[D.pulau.isin(pulau_sel)].copy(), L=L, NC=NC, SH=SH, XF=XF, MA=MA, MB=MB, MP=MP, TIP=TIP,
           pulau_sel=pulau_sel, label_pulau=p)
HAL[hal][1].render(ctx)

# -*- coding: utf-8 -*-
"""Tab — Simulator Kebijakan: jika anggaran hanya cukup untuk k kab/kota, berapa orang miskin terjangkau per aturan penargetan?
Juga: biaya keterlambatan data (data lama vs nowcast SATRIA vs kenyataan 2026)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from . import peta
from .core import (GOLD, INK, INK2, NASIONAL, NAVY, SRC_BPS, SRC_SAT, TEAL, angka, kepala, kpi_grid, pendek, sumber, tampil,
                   tema)
from .style import tinggi

# urutan slot warna tetap (lolos validator CVD untuk pasangan bersebelahan pada grafik garis)
ATURAN = {
    "P0 % tertinggi": ("p0_2026", "#257de0"),
    "Jumlah miskin terbanyak": ("miskin_jiwa_2026", "#f47230"),
    "Indeks SATRIA": ("skor_prioritas", "#00b894"),
    "Satelit saja (tanpa survei)": ("_sat_miskin", "#f2a600"),
    "Data lama (P0 2025)": ("_p0_lama", "#6a4ce2"),
}


def urutan(D, aturan):
    col = ATURAN[aturan][0]
    return D.sort_values(col, ascending=False).kode_bps.values


def render(c):
    D = c["D"].copy()
    H = "(var(--B) - 6.5rem)"
    tinggi({"t_s_ctl": f"calc({H} * .53 - 0.3125rem)", "c_s_kur": f"calc{H}", "c_s_map": f"calc({H} * .47 - 0.3125rem)",
            "t_s_hasil": f"calc{H}"})
    D["_sat_miskin"] = D.p0_satelit / 100 * D.penduduk_2024
    D["_p0_lama"] = D.p0_2025
    tot_miskin = D.miskin_jiwa_2026.sum()
    tot_pend = D.penduduk_2024.sum()
    # ------------------------------------------------ biaya keterlambatan data (2025 → 2026)
    naik = D[D.p0_2026 > D.p0_2025]
    miskin_baru = float(((naik.p0_2026 - naik.p0_2025) / 100 * naik.penduduk_2024).sum())
    top_true = set(D.nlargest(50, "p0_2026").kode_bps)
    salah_lama = 50 - len(top_true & set(D.nlargest(50, "p0_2025").kode_bps))
    salah_now = 50 - len(top_true & set(D.nlargest(50, "nowcast_2026").kode_bps))
    kpi_grid([
        ("Jeda data resmi", "8<small> bulan</small>", f"survei Maret → rilis {NASIONAL['rilis_kab']}", "#c34517"),
        ("Wilayah P0-nya naik 2025→26", f"{len(naik)}", f"±{angka(miskin_baru / 1e3, 0)} ribu miskin baru tak terlihat data lama", "#992e01"),
        ("Salah pilih · data lama", f"{salah_lama}", "dari 50 termiskin bila memakai P0 2025", "#6a4ce2"),
        ("Salah pilih · nowcast SATRIA", f"{salah_now}", f"dari 50 — tersedia {NASIONAL['jeda_hari']} hari lebih awal", TEAL),
        ("Total orang miskin (est.)", f"{angka(tot_miskin / 1e6, 2)}<small> juta</small>", "P0 2026 × penduduk 2024", NAVY),
    ])
    A, B, C = st.columns([.95, 1.45, 1.05])
    with A:
        with st.container(key="t_s_ctl"):
            kepala("Atur skenario anggaran", "Program hanya mampu menjangkau <b>k</b> kab/kota — aturan mana yang paling banyak menjangkau "
                   "orang miskin?", ("SIMULATOR",))
            k = st.slider("Jumlah kab/kota yang diintervensi (k)", 10, 300, 50, 5, key="s_k")
            pil = st.pills("Aturan penargetan (maks. 4)", list(ATURAN), selection_mode="multi", default=list(ATURAN)[:4], key="s_rule") or []
            pil = pil[:4] or list(ATURAN)[:1]
            fokus = st.selectbox("Tampilkan di peta", pil, key="s_fokus")
        with st.container(key="c_s_map"):
            kepala(f"{k} kab/kota terpilih · {fokus}", chips=("GEOSPASIAL",))
            sel = set(urutan(D, fokus)[:k])
            D["_pilih"] = np.where(D.kode_bps.isin(sel), "Terpilih", "Tidak terpilih")
            ket = ("P0 2026 <b>" + D.p0_2026.map(lambda v: angka(v)) + "%</b> · ±" + (D.miskin_jiwa_2026 / 1e3).map(lambda v: angka(v, 1))
                   + " ribu miskin<br>" + D._pilih)
            fig = peta.kategori(D, "_pilih", {"Terpilih": ATURAN[fokus][1], "Tidak terpilih": "#e6e4df"}, ket.values,
                                view=peta.pusat(D, W=520, H=250))
            tampil(fig, f"s_map_{fokus}_{k}")
    # ------------------------------------------------ kurva penargetan
    kurva = {}
    for a in pil:
        o = urutan(D, a)
        m = D.set_index("kode_bps").loc[o]
        kurva[a] = dict(miskin=np.r_[0, np.cumsum(m.miskin_jiwa_2026.values)] / tot_miskin * 100,
                        pend=np.r_[0, np.cumsum(m.penduduk_2024.values)] / tot_pend * 100,
                        n20=np.r_[0, np.cumsum((m.p0_2026.values >= 20).astype(int))])
    with B, st.container(key="c_s_kur"):
        kepala("Kurva penargetan: % orang miskin terjangkau vs jumlah kab/kota",
               "Makin cepat naik, makin efisien. Garis putus = pemilihan acak.", ("KURVA CAKUPAN",))
        xs = np.arange(0, 515)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=xs, y=xs / 514 * 100, mode="lines", name="Acak (rata-rata)", line=dict(color="#b8b6b0", dash="dash", width=1.4),
                                 hoverinfo="skip"))
        for a in pil:
            col = ATURAN[a][1]
            fig.add_trace(go.Scatter(x=xs, y=kurva[a]["miskin"], mode="lines", name=a, line=dict(color=col, width=2.4),
                                     hovertemplate=a + "<br>k = %{x}: <b>%{y:.1f}%</b> orang miskin<extra></extra>"))
            fig.add_trace(go.Scatter(x=[k], y=[kurva[a]["miskin"][k]], mode="markers+text", showlegend=False,
                                     marker=dict(size=10, color=col, line=dict(color="white", width=2)),
                                     text=[f"{angka(kurva[a]['miskin'][k], 0)}%"], textposition="middle right",
                                     textfont=dict(size=11, color=INK), hoverinfo="skip"))
        fig.add_vline(x=k, line=dict(color=NAVY, width=1, dash="dot"))
        tema(fig, legend=True, l=46, r=10, t=4, b=40).update_layout(
            xaxis=dict(title="Jumlah kab/kota yang diintervensi (diurutkan menurut aturan)", range=[0, 514]),
            yaxis=dict(title="% orang miskin nasional terjangkau", range=[0, 101], ticksuffix="%"),
            legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom", font=dict(size=10)))
        tampil(fig, f"s_kur_{k}")
        sumber(SRC_BPS + " · jumlah orang miskin = P0 2026 × penduduk 2024 (estimasi)")
    with C, st.container(key="t_s_hasil"):
        kepala(f"Hasil pada k = {k}", chips=("PERBANDINGAN",))
        rows = ""
        for a in pil:
            kv = kurva[a]
            rows += (f"<tr><td><i class='dot' style='background:{ATURAN[a][1]}'></i>{a}</td><td class='n'><b>{angka(kv['miskin'][k], 1)}%</b></td>"
                     f"<td class='n'>{angka(kv['pend'][k], 1)}%</td><td class='n'>{int(kv['n20'][k])}</td></tr>")
        st.html(f"<table class='tbl one'><tr><th>Aturan</th><th class='n'>Miskin terjangkau</th><th class='n'>Penduduk</th>"
                f"<th class='n'>P0≥20%</th></tr>{rows}</table>")
        if len(pil) >= 2:
            best = max(pil, key=lambda a: kurva[a]["miskin"][k])
            worst = min(pil, key=lambda a: kurva[a]["miskin"][k])
            gap = (kurva[best]["miskin"][k] - kurva[worst]["miskin"][k]) / 100 * tot_miskin
            st.html(f"""<div class='txt' style='margin-top:.4rem'><ul>
<li>Pada <b>k = {k}</b>, aturan <b>{best}</b> menjangkau <b>{angka(kurva[best]['miskin'][k], 1)}%</b> orang miskin; <b>{worst}</b> hanya
{angka(kurva[worst]['miskin'][k], 1)}% — selisih ±<b>{angka(gap / 1e6, 2)} juta orang</b>.</li>
<li><b>Dilema:</b> P0 tertinggi menyasar wilayah terparah (Papua, NTT) tetapi sedikit orang; jumlah terbanyak menyasar Jawa yang padat.
Indeks SATRIA menyeimbangkan keduanya.</li>
<li><b>Tanpa survei pun bisa:</b> urutan dari satelit saja jauh di atas acak.</li></ul></div>""")
        st.html(f"""<div class='callout red' style='margin-top:.3rem'><b>Biaya keterlambatan data.</b> Memilih 50 termiskin dengan angka tahun lalu
→ <b>{salah_lama}</b> salah pilih; nowcast SATRIA (siap Agustus) → <b>{salah_now}</b>. Di {len(naik)} wilayah yang P0-nya naik, ±<b>{angka(miskin_baru / 1e3, 0)} ribu</b>
orang miskin baru belum terlihat data lama.</div>""")

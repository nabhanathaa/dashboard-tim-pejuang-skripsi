# -*- coding: utf-8 -*-
"""Tab 3 — Peta Radar: penjelajah geospasial 514 kab/kota; banyak lapisan; klik wilayah → profil ringkas + tren."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from . import peta
from .core import (tip_warna, CAT3, GOLD, INK, LISA_C, NAVY, PRIOR_C, SEQ, SEQ5, SEQ_CS, SRC_BPS, SRC_SAT, STATUS_C, TEAL, angka, kepala,
                   pendek, sumber, tampil, tema)
from .style import tinggi

LAPIS = {
    "p0": ("P0 resmi BPS (pilih tahun)", "Kemiskinan"),
    "p0_satelit": ("Perkiraan P0 dari citra satelit 2026", "Kemiskinan"),
    "residual": ("Kemiskinan tersembunyi (resmi − satelit)", "Kemiskinan"),
    "lebar_pi": ("Ketidakpastian perkiraan satelit (lebar interval 90%)", "Kemiskinan"),
    "turun_19_26": ("Penurunan P0 2019 → 2026", "Dinamika"),
    "proyeksi_2027": ("Proyeksi indikatif P0 Maret 2027", "Dinamika"),
    "tipologi": ("Tipologi wajah kemiskinan", "Analisis"),
    "lisa": ("Klaster spasial LISA (P0 2026)", "Analisis"),
    "kelas_prioritas": ("Kelas prioritas intervensi", "Analisis"),
}
P0_EDGES = [5, 10, 15, 20, 30]


def render(c):
    D, F, XF, MA, TIP, L = c["D"], c["F"], c["XF"], c["MA"], c["TIP"], c["L"]
    tinggi({"c_p_map": "var(--B)", "t_p_ctrl": "16.5rem", "c_p_prof": "calc(var(--B) - 17.125rem)"})
    lab_f = MA["label"]
    opsi = list(LAPIS) + ["f:" + f for f in MA["fitur"] if f not in ("lat", "lon", "is_kota")]
    Lc, Rc = st.columns([1.75, 1])
    with Rc, st.container(key="t_p_ctrl"):
        kepala("Pengaturan peta", chips=("KONTROL LAPISAN",))
        var = st.selectbox("Lapisan", opsi, key="p_var",
                           format_func=lambda k: f"{LAPIS[k][1]} · {LAPIS[k][0]}" if k in LAPIS else f"Fitur satelit · {lab_f[k[2:]][0]}")
        tahun, anim = 2026, False
        if var == "p0":
            t1, t2 = st.columns([1, 1.7], vertical_alignment="bottom")
            anim = t1.toggle("▶ Animasi 2019→2026", value=False, key="p_anim", help="Putar perubahan P0 tahun demi tahun di peta.")
            if not anim:
                tahun = t2.select_slider("Tahun (Maret)", list(range(2019, 2027)), value=2026, key="p_th")
            else:
                t2.html("<div class='ks'>Tekan <b>▶ Putar</b> di pojok kiri atas peta.</div>")
        provs = sorted(F.provinsi.unique())
        p1, p2 = st.columns([1.7, 1], vertical_alignment="bottom")
        pv = p1.multiselect("Fokus provinsi", provs, key="p_prov", placeholder="Semua provinsi")
        if p2.button("Lampung", key="p_lpg", icon=":material/near_me:", width="stretch", help="Sorot Provinsi Lampung (tuan rumah)"):
            st.session_state["p_prov"] = ["Lampung"]
            st.rerun()
    G = F[F.provinsi.isin(pv)] if pv else F
    G = G.copy().reset_index(drop=True)
    if var.startswith("f:"):
        f = var[2:]
        G["_v"] = XF.set_index("kode_bps").loc[G.kode_bps, f].values
        nm, kel, sat = lab_f[f]
    # ---------------------------------------------------------- bangun peta
    view = peta.pusat(G)
    ket_dasar = "P0 2026: <b>" + G.p0_2026.map(lambda v: angka(v)) + "%</b>"
    if var == "p0" and anim:
        fig = peta.animasi(G, list(range(2019, 2027)), P0_EDGES, SEQ[1:], title="P0 (%)")
        judul, sub = "Perjalanan kemiskinan 2019 → 2026", "Tekan ▶ untuk memutar. Perhatikan lonjakan 2020–2021 (pandemi) lalu penurunan bertahap."
    elif var == "p0":
        col = f"p0_{tahun}"
        idx, labels = peta.ambang(G[col], P0_EDGES)
        fig = peta.kelas(G, idx, labels, SEQ[1:], ("P0 " + str(tahun) + ": <b>" + G[col].map(lambda v: angka(v)) + "%</b>").values,
                         view, title=f"P0 {tahun} (%)")
        judul, sub = f"Persentase penduduk miskin, Maret {tahun}", "Kelas ambang tetap sehingga peta antartahun sebanding. Geser tahun untuk melihat perubahan."
    elif var == "p0_satelit":
        idx, labels = peta.ambang(G.p0_satelit, P0_EDGES)
        ket = ("Perkiraan satelit: <b>" + G.p0_satelit.map(lambda v: angka(v)) + "%</b> (90%: " + G.lo90.map(lambda v: angka(v, 1))
               + "–" + G.hi90.map(lambda v: angka(v, 1)) + ")<br>" + ket_dasar)
        fig = peta.kelas(G, idx, labels, SEQ[1:], ket.values, view, title="P0 satelit (%)")
        judul, sub = "P0 diperkirakan hanya dari citra satelit", "Setiap nilai adalah prediksi out-of-fold: model tidak melihat P0 wilayah itu saat dilatih."
    elif var == "residual":
        ket = ket_dasar + " · satelit " + G.p0_satelit.map(lambda v: angka(v)) + "%<br>Selisih <b>" + \
            G.residual.map(lambda v: angka(v, 1, True)) + " poin</b> · " + G.status_satelit
        fig = peta.divergen(G, "residual", 8, ket.values, view, title="poin persen")
        judul, sub = "Kemiskinan tersembunyi", "Merah: lebih miskin daripada wilayah lain yang secara fisik serupa. Biru: lebih sejahtera daripada kondisi fisiknya."
    elif var == "lebar_pi":
        fig = peta.kontinu(G, "lebar_pi", SEQ_CS, 0, float(G.lebar_pi.quantile(.97)),
                           ("Interval 90%: " + G.lo90.map(lambda v: angka(v, 1)) + "–" + G.hi90.map(lambda v: angka(v, 1))
                            + "%<br>lebar <b>" + G.lebar_pi.map(lambda v: angka(v, 1)) + " poin</b>").values, view, title="poin persen")
        judul, sub = "Seberapa yakin model?", "Lebar interval konformal 90%. Makin gelap = makin tidak pasti; survei lapangan paling bernilai di wilayah ini."
    elif var == "turun_19_26":
        ket = ("2019: " + G.p0_2019.map(lambda v: angka(v)) + "% → 2026: " + G.p0_2026.map(lambda v: angka(v)) + "%<br>Turun <b>"
               + G.turun_19_26.map(lambda v: angka(v, 2, True)) + " poin</b>")
        fig = peta.divergen(G.assign(_d=-G.turun_19_26), "_d", 5, ket.values, view, title="perubahan (poin)<br>biru = turun")
        judul, sub = "Kemajuan 2019 → 2026", "Biru = kemiskinan turun; merah = naik. Pandemi 2020–2021 sempat menaikkan P0 di banyak wilayah."
    elif var == "proyeksi_2027":
        idx, labels = peta.ambang(G.proyeksi_2027, P0_EDGES)
        ket = ("Proyeksi 2027: <b>" + G.proyeksi_2027.map(lambda v: angka(v)) + "%</b> (90%: " + G.pr_lo.map(lambda v: angka(v, 1)) + "–"
               + G.pr_hi.map(lambda v: angka(v, 1)) + ")<br>" + ket_dasar)
        fig = peta.kelas(G, idx, labels, SEQ[1:], ket.values, view, title="Proyeksi 2027 (%)")
        judul, sub = "Proyeksi indikatif P0 Maret 2027", "LightGBM pada lag P0; galat uji historis ±0,4–0,6 poin. Ini sinyal dini, bukan angka resmi."
    elif var in ("tipologi", "lisa", "kelas_prioritas"):
        cmap = {"tipologi": tip_warna(TIP),
                "lisa": LISA_C, "kelas_prioritas": PRIOR_C}[var]
        ket = (LAPIS[var][0] + ": <b>" + G[var].astype(str) + "</b><br>" + ket_dasar).values
        fig = peta.kategori(G, var, cmap, ket, view)
        judul = LAPIS[var][0]
        sub = {"tipologi": "Klaster dari vektor SHAP: wilayah dikelompokkan menurut ALASAN model menilai mereka miskin.",
               "lisa": "Local Moran's I (k = 6 tetangga, 999 permutasi, p < 0,05).",
               "kelas_prioritas": "Indeks multikriteria (bobot dasar). Ubah bobot di tab Prioritas & Rekomendasi."}[var]
        ct = G[var].value_counts()
        st.session_state["_leg"] = "".join(f"<span><i style='background:{w}'></i>{k} <span style='color:#7a8699'>({int(ct.get(k, 0))})</span></span>"
                                           for k, w in cmap.items())
    else:
        idx, labels = peta.kuantil(G["_v"], 5, 1 if G["_v"].abs().max() < 1000 else 0)
        fig = peta.kelas(G, idx, labels, SEQ5, (nm + ": <b>" + G["_v"].map(lambda v: angka(v, 2)) + "</b> " + sat + "<br>" + ket_dasar).values,
                         view, title=sat)
        judul, sub = f"{nm}", f"Kelompok sensor: {kel}. Kelas kuantil (jumlah wilayah per kelas sama)."
    with Lc, st.container(key="c_p_map"):
        kepala(judul, sub, ("GEOSPASIAL", f"{len(G)} WILAYAH"))
        if var in ("tipologi", "lisa", "kelas_prioritas"):
            st.html(f"<div class='leg'>{st.session_state.get('_leg', '')}</div>")
        ev = tampil(fig, f"p_map_{var}_{int(anim)}", **({} if anim else dict(on_select="rerun", selection_mode="points")))
        sumber(SRC_BPS + " · " + SRC_SAT + " · klik wilayah untuk profil")
    pilih = None
    try:
        pts = ev.selection.points if ev else []
        if pts:
            pilih = int(pts[0].get("location"))
    except Exception:
        pilih = None
    with Rc, st.container(key="c_p_prof"):
        if pilih is not None and (D.kode_bps == pilih).any():
            profil(D[D.kode_bps == pilih].iloc[0], L, D)
        else:
            r = G.nsmallest(1, "peringkat").iloc[0]
            st.html("<div class='ks'>Klik wilayah di peta · kini: prioritas tertinggi pada tampilan ini.</div>")
            profil(r, L, D)


def profil(r, L, D):
    pc = {"Lebih miskin dari citra satelit": "#c34517", "Lebih sejahtera dari citra satelit": "#1757ac"}.get(r.status_satelit, "#7a8699")
    st.html(f"""<div class='kh'><div class='kt'>{pendek(r.nama)}</div><div class='chips'><span class='chip'>PROFIL</span></div></div>
<div class='ks'>{r.provinsi} · {r.pulau} · {angka(r.penduduk_2024 / 1000, 0)} ribu jiwa · ±{angka(r.miskin_jiwa_2026 / 1000, 1)} ribu miskin</div>
<table class='tbl' style='margin-top:0.25rem'>
<tr><td>P0 resmi 2026</td><td class='n'><b>{angka(r.p0_2026)}%</b></td><td>termiskin ke-{int((D.p0_2026 > r.p0_2026).sum() + 1)} dari 514</td></tr>
<tr><td>Perkiraan satelit</td><td class='n'><b>{angka(r.p0_satelit)}%</b></td><td>90%: {angka(r.lo90, 1)}–{angka(r.hi90, 1)}</td></tr>
<tr><td>Status</td><td colspan=2><span style='color:{pc};font-weight:700'>{r.status_satelit}</span></td></tr>
<tr><td>Tipologi</td><td colspan=2><b>{r.tipologi}</b></td></tr>
<tr><td>Prioritas</td><td colspan=2><b>{r.kelas_prioritas}</b> · peringkat {int(r.peringkat)} / 514</td></tr>
<tr><td>Proyeksi 2027</td><td class='n'><b>{angka(r.proyeksi_2027)}%</b></td><td>90%: {angka(r.pr_lo, 1)}–{angka(r.pr_hi, 1)}</td></tr>
</table>""")
    s = L[L.kode_bps == r.kode_bps].sort_values("tahun")
    fig = go.Figure(go.Scatter(x=s.tahun, y=s.p0, mode="lines+markers", line=dict(color=NAVY, width=2),
                               marker=dict(size=7, color=NAVY, line=dict(color="white", width=1.5)),
                               hovertemplate="Maret %{x}: <b>%{y:.2f}%</b><extra></extra>"))
    fig.add_trace(go.Scatter(x=[2026, 2027], y=[r.p0_2026, r.proyeksi_2027], mode="lines+markers",
                             line=dict(color=GOLD, width=2, dash="dot"), marker=dict(size=8, color=GOLD, symbol="diamond"),
                             hovertemplate="Proyeksi %{x}: <b>%{y:.2f}%</b><extra></extra>"))
    fig.add_trace(go.Scatter(x=[2027, 2027], y=[r.pr_lo, r.pr_hi], mode="lines", line=dict(color=GOLD, width=6), opacity=.35,
                             hoverinfo="skip"))
    tema(fig, l=34, r=8, t=6, b=24).update_layout(yaxis=dict(title="P0 (%)", ticksuffix=""), xaxis=dict(dtick=1, tickfont=dict(size=10)))
    tampil(fig, f"p_spark_{r.kode_bps}", cfg={"displayModeBar": False, "scrollZoom": False})
    st.html("<div class='src'>Garis = P0 resmi BPS 2019–2026; berlian emas = proyeksi indikatif 2027 (rentang 90%).</div>")

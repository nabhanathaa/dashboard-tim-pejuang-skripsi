# -*- coding: utf-8 -*-
"""Tab 7 — Profil Wilayah: 'Asisten SATRIA' (narasi otomatis berbasis angka), tren & proyeksi, waterfall SHAP, pembanding."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .core import GOLD, INK, INK2, NAVY, SRC_BPS, TEAL, angka, kepala, narasi, pendek, sumber, tampil, tema, tip_warna
from .style import tinggi

NAIK, TURUN = "#d0421b", "#1757ac"


def render(c):
    D, L, NC, SH, XF, MA, TIP = c["D"], c["L"], c["NC"], c["SH"], c["XF"], c["MA"], c["TIP"]
    tinggi({"t_w_nar": "calc(var(--B) - 3.25rem)", "c_w_tren": "calc((var(--B) - 3.25rem) * .56 - 0.3125rem)",
            "c_w_peer": "calc((var(--B) - 3.25rem) * .44 - 0.3125rem)", "c_w_shap": "calc(var(--B) - 3.25rem)"})
    lab = MA["label"]
    urut = D.sort_values(["provinsi", "nama"])
    opsi = urut.kode_bps.tolist()
    nm = dict(zip(D.kode_bps, D.nama_pendek + " — " + D.provinsi))
    default = int(D.loc[D.nama == "Kabupaten Lampung Utara", "kode_bps"].iloc[0]) if (D.nama == "Kabupaten Lampung Utara").any() else opsi[0]
    a, b, c_ = st.columns([2.2, 1, 1], vertical_alignment="center")
    kode = a.selectbox("Pilih kabupaten/kota", opsi, index=opsi.index(st.session_state.get("w_kode", default)), key="w_sel",
                       format_func=lambda k: nm[k], label_visibility="collapsed", placeholder="Cari kab/kota…")
    if b.button("Wilayah prioritas teratas", key="w_top", icon=":material/flag:", width="stretch"):
        st.session_state["w_kode"] = int(D.nsmallest(1, "peringkat").kode_bps.iloc[0])
        st.session_state.pop("w_sel", None)
        st.rerun()
    if c_.button("Kemiskinan tersembunyi terbesar", key="w_hid", icon=":material/visibility:", width="stretch"):
        st.session_state["w_kode"] = int(D.nlargest(1, "z_residual").kode_bps.iloc[0])
        st.session_state.pop("w_sel", None)
        st.rerun()
    r = D[D.kode_bps == kode].iloc[0]
    A, B, C = st.columns([1.05, 1.2, 1])
    with A, st.container(key="t_w_nar"):
        kepala(pendek(r.nama), f"{r.provinsi} · {r.pulau} · {angka(r.penduduk_2024 / 1000, 0)} ribu jiwa · {r.jenis}",
               ("ASISTEN SATRIA",))
        st.html(f"<div class='callout teal' style='font-size:.7rem;margin-bottom:0.25rem'><b>Narasi otomatis berbasis aturan:</b> setiap kalimat "
                f"disusun dari angka yang sudah dihitung pipeline — tidak memakai model bahasa sehingga tidak ada angka karangan.</div>")
        st.html(f"<div class='txt'><p>{narasi(r, D, SH, MA, TIP, lab)}</p></div>")
        tid = str(int(r.tipologi_id))
        items = "".join(f"<li>{x}</li>" for x in TIP["rekom"][tid][:3])
        col = tip_warna(TIP)[r.tipologi]
        st.html(f"""<div class='rek' style='margin-top:0.375rem'><h4><i style='background:{col}'></i>Rekomendasi untuk {pendek(r.nama)}</h4><ul>{items}
{'<li><b>Verifikasi lapangan:</b> kondisi fisik tidak mencerminkan kesejahteraan — targetkan rumah tangga, bukan wilayah.</li>' if r.status_satelit.startswith('Lebih miskin') else ''}
</ul></div>""")
    with B:
        with st.container(key="c_w_tren"):
            kepala("Lintasan P0: resmi, nowcast, dan proyeksi", chips=("TREN", "2019–2027"))
            s = L[L.kode_bps == kode].sort_values("tahun")
            pv = [r[f"p0prov_{t}"] for t in range(2019, 2027)]
            n = NC[NC.kode_bps == kode]
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=list(range(2019, 2027)), y=pv, mode="lines", name=f"Provinsi ({r.provinsi})",
                                     line=dict(color="#9aa3b2", width=1.6, dash="dot"), hovertemplate="Provinsi %{x}: %{y:.2f}%<extra></extra>"))
            fig.add_trace(go.Scatter(x=s.tahun, y=s.p0, mode="lines+markers", name="P0 resmi BPS", line=dict(color=NAVY, width=2.4),
                                     marker=dict(size=8, color=NAVY, line=dict(color="white", width=1.5)),
                                     hovertemplate="Resmi %{x}: <b>%{y:.2f}%</b><extra></extra>"))
            fig.add_trace(go.Scatter(x=n.tahun, y=n.nowcast, mode="markers", name="Nowcast SATRIA (Agustus)",
                                     error_y=dict(type="data", array=n.nowcast_q90, color=TEAL, thickness=1.2, width=5),
                                     marker=dict(size=10, color=TEAL, symbol="diamond", line=dict(color="white", width=1)),
                                     hovertemplate="Nowcast %{x}: <b>%{y:.2f}%</b><extra></extra>"))
            fig.add_trace(go.Scatter(x=[2026, 2027], y=[r.p0_2026, r.proyeksi_2027], mode="lines+markers", name="Proyeksi 2027",
                                     line=dict(color=GOLD, width=2, dash="dash"), marker=dict(size=[0, 10], color=GOLD, symbol="star"),
                                     error_y=dict(type="data", array=[0, r.pr_hi - r.proyeksi_2027], arrayminus=[0, r.proyeksi_2027 - r.pr_lo],
                                                  color=GOLD, thickness=1.4, width=6),
                                     hovertemplate="%{x}: <b>%{y:.2f}%</b><extra></extra>"))
            tema(fig, legend=True, l=40, r=8, t=4, b=26).update_layout(
                yaxis=dict(title="P0 (%)"), xaxis=dict(dtick=1), legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom", font=dict(size=10)))
            tampil(fig, f"w_tren_{kode}")
            sumber(SRC_BPS + " · nowcast = estimator rasio-provinsi (uji out-of-time) · proyeksi = LightGBM lag")
        with st.container(key="c_w_peer"):
            kepala(f"Posisi di antara kab/kota se-{r.provinsi}", chips=("PEMBANDING",))
            P = D[D.provinsi == r.provinsi].sort_values("p0_2026")
            colr = [GOLD if k == kode else "#cfd6e2" for k in P.kode_bps]
            fig = go.Figure(go.Bar(x=P.nama_pendek.str.replace("Kota ", "Kt. "), y=P.p0_2026, marker=dict(color=colr, cornerradius=3),
                                   customdata=np.c_[P.p0_satelit], hovertemplate="<b>%{x}</b><br>P0 2026 %{y:.2f}%<br>satelit %{customdata[0]:.2f}%<extra></extra>"))
            fig.add_trace(go.Scatter(x=P.nama_pendek.str.replace("Kota ", "Kt. "), y=P.p0_satelit, mode="markers", name="Perkiraan satelit",
                                     marker=dict(symbol="line-ew-open", size=14, color=NAVY, line=dict(width=2)), hoverinfo="skip"))
            tema(fig, l=34, r=6, t=4, b=6).update_layout(xaxis=dict(showticklabels=len(P) <= 24, tickangle=-45, tickfont=dict(size=8.5)),
                                                        yaxis=dict(title="P0 2026 (%)"), bargap=.2)
            tampil(fig, f"w_peer_{kode}", cfg={"displayModeBar": False, "scrollZoom": False})
            st.html("<div class='src'>Batang emas = wilayah terpilih; garis navy = perkiraan satelit.</div>")
    with C, st.container(key="c_w_shap"):
        kepala("Mengapa model menilai wilayah ini?", "Waterfall SHAP: dari rata-rata nasional ke perkiraan model final (poin persen).",
               ("XAI", "LOKAL"))
        sh = SH[SH.kode_bps == kode].drop(columns="kode_bps").iloc[0]
        top = sh.reindex(sh.abs().sort_values(ascending=False).index)
        k = 9
        main, rest = top.iloc[:k], top.iloc[k:].sum()
        xv = XF[XF.kode_bps == kode].iloc[0]
        labels = [f"{lab[f][0]} = {angka(xv[f], 2)}" for f in main.index] + ["Fitur lainnya"]
        vals = list(main.values) + [rest]
        base = MA["shap_base"]
        fig = go.Figure(go.Waterfall(
            orientation="h", y=["Rata-rata nasional"] + labels + ["Perkiraan model"], x=[base] + vals + [0],
            measure=["absolute"] + ["relative"] * len(vals) + ["total"],
            text=[angka(base, 1)] + [angka(v, 1, True) for v in vals] + [angka(base + sum(vals), 1)], textposition="outside",
            textfont=dict(size=10, color=INK), cliponaxis=False,
            increasing=dict(marker=dict(color=NAIK)), decreasing=dict(marker=dict(color=TURUN)), totals=dict(marker=dict(color=NAVY)),
            connector=dict(line=dict(color="#c9cfd9", width=1)), hovertemplate="%{y}: %{x:.2f}<extra></extra>"))
        tema(fig, l=6, r=40, t=4, b=24).update_layout(yaxis=dict(autorange="reversed", tickfont=dict(size=9.8, color=INK)),
                                                     xaxis=dict(title="P0 (%)"))
        tampil(fig, f"w_shap_{kode}", cfg={"displayModeBar": False, "scrollZoom": False})
        st.html(f"<div class='src'>Merah = menaikkan, biru = menurunkan perkiraan P0. Model final dilatih pada seluruh 514 wilayah; "
                f"angka out-of-fold di peta = {angka(r.p0_satelit, 2)}%.</div>")

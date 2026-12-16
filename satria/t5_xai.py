# -*- coding: utf-8 -*-
"""Tab 5 — Mengapa miskin? XAI: SHAP global, dependence plot, tipologi 'wajah kemiskinan' (klaster SHAP)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .core import kecil, BLUE, CAT3, INK, INK2, NAVY, SRC_SAT, angka, kepala, pendek, sumber, tampil, tema, tip_warna
from .style import tinggi

NAIK, TURUN = "#d0421b", "#1757ac"


def render(c):
    D, F, SH, XF, MA, TIP = c["D"], c["F"], c["SH"], c["XF"], c["MA"], c["TIP"]
    tinggi({"c_x_imp": "var(--B)", "c_x_dep": "calc(var(--B) * .56 - 0.3125rem)", "c_x_share": "calc(var(--B) * .44 - 0.3125rem)",
            "t_x_tip": "var(--B)"})
    lab = MA["label"]
    rb = next(m["r2"] for m in MA["model"] if m["skenario"] == "B" and m["model"] == MA["terbaik"])
    idx = D.pulau.isin(c["pulau_sel"]).values
    S = SH.drop(columns="kode_bps")[idx]
    X = XF.drop(columns="kode_bps")[idx]
    A, B, C = st.columns([1, 1.12, 1])
    with A, st.container(key="c_x_imp"):
        kepala("Apa yang paling menentukan perkiraan kemiskinan?",
               "Rata-rata |SHAP| = besar pengaruh fitur terhadap perkiraan P0 (poin persen). Merah: makin tinggi nilainya → makin miskin; "
               "biru: makin tinggi → makin sejahtera.", ("XAI", "SHAP"))
        imp = pd.DataFrame({"f": S.columns, "v": np.abs(S).mean().values})
        imp["arah"] = [pd.Series(X[f].values).corr(pd.Series(S[f].values), method="spearman") if X[f].std() > 0 else 0 for f in imp.f]
        imp = imp.sort_values("v", ascending=True).tail(16)
        imp["nm"] = [f"{lab[f][0]}" for f in imp.f]
        imp["kel"] = [lab[f][1] for f in imp.f]
        col = ["#8f86b8" if k == "Lokasi" else NAIK if a > 0.15 else TURUN if a < -0.15 else "#a8a6a0" for a, k in zip(imp.arah, imp.kel)]
        fig = go.Figure(go.Bar(x=imp.v, y=imp.nm, orientation="h", marker=dict(color=col, cornerradius=4),
                               text=[angka(v, 2) for v in imp.v], textposition="outside", cliponaxis=False,
                               textfont=dict(size=10, color=INK), customdata=np.c_[imp.kel, imp.arah.round(2)],
                               hovertemplate="<b>%{y}</b><br>Kelompok: %{customdata[0]}<br>rata-rata |SHAP| %{x:.3f} poin"
                                             "<br>korelasi nilai–SHAP ρ = %{customdata[1]}<extra></extra>"))
        tema(fig, l=6, r=36, t=4, b=6).update_layout(xaxis=dict(visible=False), yaxis=dict(tickfont=dict(size=10.3, color=INK)), bargap=.3)
        tampil(fig, "x_imp", cfg={"displayModeBar": False, "scrollZoom": False})
        st.html("<div class='leg'><span><i style='background:#d0421b'></i>menaikkan P0</span><span><i style='background:#1757ac'></i>menurunkan P0</span>"
                "<span><i style='background:#a8a6a0'></i>tidak searah</span><span><i style='background:#8f86b8'></i>posisi geografis</span></div>"
                "<div class='callout' style='font-size:.72rem;padding:0.3125rem 0.5625rem;margin-top:3px'><b>Mengapa posisi geografis paling kuat?</b> Koordinat menangkap "
                "ketimpangan struktural barat–timur (sejarah pembangunan, harga, konektivitas antarpulau) yang tak terekam sensor. Tanpa koordinat R² "
                f"turun dari {angka(rb, 2)} ke {angka(MA['r2_tanpa_koordinat'], 2)} — faktor struktural ini nyata dan harus diakui dalam kebijakan.</div>")
        sumber("Model final LightGBM pada 514 kab/kota · TreeSHAP · " + SRC_SAT)
    with B:
        with st.container(key="c_x_dep"):
            opts = [f for f in MA["fitur"] if f not in ("lat", "lon", "is_kota")]
            a_, b_ = st.columns([1.6, 1], vertical_alignment="center")
            with a_:
                kepala("Bagaimana pengaruhnya berubah?", chips=("DEPENDENCE",))
            f = b_.selectbox("Fitur", opts, index=opts.index("ln_cahaya_pk") if "ln_cahaya_pk" in opts else 0, key="x_f",
                             format_func=lambda k: lab[k][0], label_visibility="collapsed")
            G = D[idx].assign(_x=X[f].values, _s=S[f].values)
            fig = go.Figure()
            fig.add_hline(y=0, line=dict(color="#c2c2c2", width=1))
            for t_, col in tip_warna(TIP).items():
                g = G[G.tipologi == t_]
                fig.add_trace(go.Scatter(x=g._x, y=g._s, mode="markers", name=t_, marker=dict(size=6.5, color=col, opacity=.78,
                                         line=dict(color="white", width=.6)),
                                         customdata=np.c_[g.nama_pendek, g.p0_2026],
                                         hovertemplate="<b>%{customdata[0]}</b><br>" + lab[f][0] + ": %{x:.2f}<br>SHAP %{y:+.2f} poin"
                                                       "<br>P0 2026 %{customdata[1]:.2f}%<extra></extra>"))
            tema(fig, legend=True, l=44, r=8, t=4, b=36).update_layout(
                xaxis=dict(title=f"{lab[f][0]} ({lab[f][2]})"), yaxis=dict(title="Kontribusi ke P0 (poin)"),
                legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom", font=dict(size=10)))
            tampil(fig, f"x_dep_{f}")
            st.html("<div class='src'>Titik di atas garis nol = fitur ini menaikkan perkiraan P0 wilayah tersebut. Fitur yang berkorelasi kuat "
                    "dengan posisi geografis (mis. waktu tempuh) dapat tampak tak intuitif karena efeknya terbagi dengan fitur lokasi.</div>")
        with st.container(key="c_x_share"):
            kepala("Pangsa wilayah vs pangsa orang miskin", "Tipologi dengan P0 terendah justru menampung orang miskin terbanyak.",
                   ("KEJUTAN DATA",))
            st_ = TIP["statistik"]
            names = [TIP["nama"][str(i)] for i in range(3)]
            wil = [st_[str(i)]["n"] / 514 * 100 for i in range(3)]
            msk = [st_[str(i)]["pangsa_miskin"] * 100 for i in range(3)]
            fig = go.Figure()
            for i, (nm, col) in enumerate(tip_warna(TIP).items()):
                fig.add_trace(go.Bar(y=["Jumlah kab/kota", "Jumlah orang miskin"], x=[wil[i], msk[i]], orientation="h", name=nm,
                                     marker=dict(color=col, line=dict(color="white", width=2)),
                                     text=[f"{angka(wil[i], 0)}%", f"{angka(msk[i], 0)}%"], textposition="inside", insidetextanchor="middle",
                                     textfont=dict(color="white", size=11),
                                     hovertemplate=nm + "<br>%{y}: %{x:.1f}%<extra></extra>"))
            tema(fig, legend=True, l=6, r=8, t=4, b=6).update_layout(barmode="stack", xaxis=dict(visible=False, range=[0, 100]),
                                                                    yaxis=dict(autorange="reversed", tickfont=dict(color=INK, size=11)),
                                                                    legend=dict(orientation="h", y=-.05, x=0, yanchor="top", font=dict(size=10)))
            tampil(fig, "x_share", cfg={"displayModeBar": False, "scrollZoom": False})
            sumber("Jumlah orang miskin = P0 2026 × penduduk 2024 (estimasi) · BPS")
    with C, st.container(key="t_x_tip"):
        kepala("Tiga wajah kemiskinan", f"Klaster k-means pada vektor SHAP (tanpa lintang/bujur): wilayah dikelompokkan menurut "
               f"<b>alasan</b> mereka miskin, bukan hanya tingkatnya. Silhouette k=3: {angka(MA['tipologi']['silhouette']['3'], 2)}.",
               ("TIPOLOGI",))
        for i, (nm, col) in enumerate(tip_warna(TIP).items()):
            s = TIP["statistik"][str(i)]
            dr = ", ".join(kecil(d["label"]) for d in s["pendorong"][:3])
            pl = ", ".join(f"{k} {v}" for k, v in list(s["pulau"].items())[:3])
            st.html(f"""<div class='rek'><h4><i style='background:{col}'></i>{nm}</h4>
<p><b>{s['n']} kab/kota</b> · P0 rata-rata <b>{angka(s['p0_rata'], 1)}%</b> · <b>{angka(s['miskin_juta'], 2)} juta</b> orang miskin
({angka(100 * s['pangsa_miskin'], 0)}% nasional)</p>
<p>{TIP['ciri'][str(i)]}</p>
<p style='color:#46546b'><b>Pendorong utama (SHAP):</b> {dr}. <b>Sebaran:</b> {pl}. Contoh: {", ".join(pendek(x) for x in s['contoh'][:3])}.</p></div>""")

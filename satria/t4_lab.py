# -*- coding: utf-8 -*-
"""Tab 4 — Lab Model: (A) peta dari satelit — 3 skenario validasi, konformal, ablasi; (B) deteksi dini — uji out-of-time."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .core import (BLUE, CAT3, GOLD, INK, INK2, NASIONAL, NAVY, SRC_BPS, SRC_SAT, STATUS_C, TEAL, angka, kepala, kpi_grid, pilih,
                   pendek, sumber, tampil, tema)
from .style import tinggi

SKEN = {"A": "A · Provinsi tanpa data", "B": "B · Sebagian wilayah tanpa data", "C": "C · Downscaling dari P0 provinsi"}


def render(c):
    mode = pilih(st, "Bagian", ["A · Peta kemiskinan dari satelit", "B · Deteksi dini sebelum rilis resmi", "C · Audit & uji ketahanan"],
                 "A · Peta kemiskinan dari satelit", "l_mode", label_visibility="collapsed")
    if mode.startswith("A"):
        bagian_a(c)
    elif mode.startswith("B"):
        bagian_b(c)
    else:
        bagian_c(c)


# ================================================================== A
def bagian_a(c):
    D, F, MA = c["D"], c["F"], c["MA"]
    tinggi({"c_la_sc": "calc(var(--B) - 9.375rem)", "c_la_cmp": "calc((var(--B) - 9.375rem) * .47 - 0.3125rem)",
            "t_la_txt": "calc((var(--B) - 9.375rem) * .53 - 0.3125rem)"})
    M = pd.DataFrame(MA["model"])
    b = M[(M.skenario == "B") & (M.model == MA["terbaik"])].iloc[0]
    a = M[(M.skenario == "A") & (M.model == "Ensembel RF + LightGBM")].iloc[0]
    cc = M[M.skenario == "C"].iloc[0]
    kpi_grid([
        ("Skenario B · R²", angka(b.r2, 2), f"{MA['terbaik']} · MAE {angka(b.mae, 2)} poin", GOLD),
        ("Korelasi peringkat", angka(b.rho, 2), "Spearman ρ — urutan miskin–sejahtera", NAVY),
        ("Tangkap kuintil termiskin", f"{angka(100 * MA['ketepatan_kuintil']['B'], 0)}<small>%</small>",
         "dari 103 kab/kota termiskin, berapa yang ditemukan", "#c34517"),
        ("Cakupan interval 90%", f"{angka(100 * MA['cakupan'], 1)}<small>%</small>", "konformal — target 90%", TEAL),
        ("Skenario A · R²", angka(a.r2, 2), "uji terberat: satu provinsi utuh disembunyikan", "#6a4ce2"),
        ("Skenario C · R²", angka(cc.r2, 2), f"satelit + P0 provinsi · ρ {angka(cc.rho, 2)}", BLUE),
    ])
    L, R = st.columns([1.25, 1])
    with L, st.container(key="c_la_sc"):
        kepala("P0 resmi vs perkiraan satelit (out-of-fold)",
               "Setiap titik = satu kab/kota, diprediksi oleh model yang TIDAK melihat P0-nya. Garis diagonal = tebakan sempurna. "
               "Ukuran ∝ √penduduk.", ("VALIDASI", "SKENARIO B"))
        G = F.copy()
        mx = float(max(G.p0_2026.max(), G.p0_satelit.max())) * 1.04
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[0, mx], y=[0, mx], mode="lines", line=dict(color="#9aa3b2", width=1.2, dash="dash"),
                                 hoverinfo="skip", showlegend=False))
        for st_, col in STATUS_C.items():
            g = G[G.status_satelit == st_]
            fig.add_trace(go.Scatter(
                x=g.p0_satelit, y=g.p0_2026, mode="markers", name=f"{st_} ({len(g)})",
                marker=dict(size=np.sqrt(g.penduduk_2024) / 90 + 4, color=col, opacity=.85, line=dict(color="white", width=1)),
                customdata=np.c_[g.nama_pendek, g.provinsi, g.lo90.round(1), g.hi90.round(1)],
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>Resmi %{y:.2f}% · satelit %{x:.2f}%"
                              "<br>interval 90%: %{customdata[2]}–%{customdata[3]}<extra></extra>"))
        tema(fig, legend=True, l=46, r=10, t=6, b=40).update_layout(
            xaxis=dict(title="Perkiraan dari citra satelit (%)", range=[0, mx]), yaxis=dict(title="P0 resmi BPS 2026 (%)", range=[0, mx]),
            legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom"))
        tampil(fig, "la_sc")
        sumber(SRC_BPS + " · " + SRC_SAT)
    with R:
        with st.container(key="c_la_cmp"):
            kepala("Perbandingan model × skenario validasi", "R² out-of-sample (makin tinggi makin baik).", ("BENCHMARK",))
            mods = ["Regresi Ridge (log)", "Random Forest", "LightGBM", "Ensembel RF + LightGBM"]
            fig = go.Figure()
            for sk, col in (("A", CAT3[1]), ("B", CAT3[0])):
                v = [M[(M.skenario == sk) & (M.model == m)].r2.iloc[0] for m in mods]
                fig.add_trace(go.Bar(y=mods, x=v, orientation="h", name=SKEN[sk], marker=dict(color=col, cornerradius=4),
                                     text=[angka(x, 2) for x in v], textposition="outside", cliponaxis=False,
                                     textfont=dict(size=10.5, color=INK), hovertemplate="%{y}: R² %{x:.3f}<extra>" + SKEN[sk] + "</extra>"))
            tema(fig, legend=True, l=6, r=34, t=4, b=6).update_layout(
                barmode="group", bargap=.28, bargroupgap=.12, xaxis=dict(visible=False, range=[0, 1]),
                yaxis=dict(autorange="reversed", tickfont=dict(color=INK, size=10.5)),
                legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom"))
            tampil(fig, "la_cmp", cfg={"displayModeBar": False, "scrollZoom": False})
        with st.container(key="t_la_txt"):
            kepala("Membaca hasil validasi", chips=("INTERPRETASI",))
            abl = pd.DataFrame(MA["ablasi"]).sort_values("turun_r2", ascending=False)
            cp = MA["cakupan_pulau"]
            st_ = MA["stabilitas"]
            lemah = min(cp, key=cp.get)
            st.html(f"""<div class='txt'><ul>
<li><b>Tiga kegunaan.</b> A: provinsi tanpa data (R² {angka(a.r2, 2)}) · B: mengisi wilayah yang datanya hilang (R² {angka(b.r2, 2)})
· C: membagi angka provinsi ke kab/kota (R² {angka(cc.r2, 2)}).</li>
<li><b>Ketidakpastian dijujurkan:</b> interval 90% mencakup {angka(100 * MA['cakupan'], 1)}% wilayah; terlemah di {lemah}
({angka(100 * cp[lemah], 0)}%) — sinyal fisik pulau kecil terbatas.</li>
<li><b>Pola spasial tertangkap:</b> residual tak lagi mengelompok (Moran's I {angka(MA['moran']['I_res'], 3)}, p {angka(MA['moran']['p_res'], 2)}).</li>
<li><b>Lintas waktu:</b> model 2024 → citra 2026 menjaga urutan (ρ {angka(st_['rho'], 2)}) tetapi bias +{angka(st_['bias'], 1)} poin
— perlu kalibrasi ulang tahunan.</li></ul></div>
<div class='src'><b>Ablasi</b> (ΔR² bila satu kelompok sensor dibuang): {' · '.join(f"{r.kelompok} −{angka(r.turun_r2, 3)}" for r in abl.itertuples())}.
Sensor saling melengkapi.</div>""")


# ================================================================== B
def bagian_b(c):
    D, F, NC, MB = c["D"], c["F"], c["NC"], c["MB"]
    H = "calc(var(--B) - 3.125rem - 8.5rem - 0.625rem)"
    tinggi({"t_lb_tl": "8.5rem", "c_lb_sc": H, "c_lb_mae": f"calc(({H[5:-1]}) * .5 - 0.3125rem)",
            "t_lb_txt": f"calc(({H[5:-1]}) * .5 - 0.3125rem)"})
    U = pd.DataFrame(MB["uji"])
    h0 = U[U.metode == MB["terbaik_h0"]].set_index("tahun")
    with st.container(key="t_lb_tl"):
        kepala("Linimasa informasi: kapan angka kemiskinan bisa diketahui?", chips=("DETEKSI DINI", f"{NASIONAL['jeda_hari']} HARI LEBIH AWAL"))
        st.html(f"""<div class='tl'>
<div class='ev'><i></i><b>Maret 2026</b><span>Susenas dilaksanakan (periode rujukan P0)</span></div>
<div class='ev g'><i></i><b>{NASIONAL['rilis_nasional']}</b><span>BPS merilis P0 nasional & provinsi → <b>SATRIA menghitung nowcast 514 kab/kota</b></span></div>
<div class='ev t'><i></i><b>±{NASIONAL['jeda_hari']} hari</b><span>Pemda & K/L sudah bisa menyusun prioritas bansos/DAK</span></div>
<div class='ev r'><i></i><b>{NASIONAL['rilis_kab']}</b><span>BPS merilis P0 kab/kota → dipakai menguji galat SATRIA</span></div></div>""")
    yr = st.session_state.get("lb_th") or 2026
    N = NC[(NC.tahun == yr)].merge(D[["kode_bps", "nama_pendek", "provinsi", "pulau", "penduduk_2024"]].rename(columns={"pulau": "pl"}),
                                   on="kode_bps")
    N = N[N.pl.isin(c["pulau_sel"])]
    N["masuk"] = (N.p0_aktual - N.nowcast).abs() <= N.nowcast_q90
    L, R = st.columns([1.25, 1])
    with L, st.container(key="c_lb_sc"):
        k1, k2 = st.columns([2.2, 1], vertical_alignment="center")
        with k1:
            kepala(f"Nowcast vs P0 resmi {yr}", f"Hanya memakai informasi per {NASIONAL['rilis_nasional'].split()[1]} {yr}. "
                   "Garis = interval konformal 90% (Mondrian per pulau).", ("OUT-OF-TIME",))
        yr = pilih(k2, "Tahun uji", [2026, 2025], 2026, "lb_th", label_visibility="collapsed", format_func=lambda t: f"Uji {t}")
        fig = go.Figure()
        mx = float(N[["p0_aktual", "nowcast"]].max().max()) * 1.04
        fig.add_trace(go.Scatter(x=[0, mx], y=[0, mx], mode="lines", line=dict(color="#9aa3b2", width=1.2, dash="dash"),
                                 hoverinfo="skip", showlegend=False))
        for ok, col, nm in ((True, CAT3[0], "Dalam interval 90%"), (False, "#c34517", "Di luar interval")):
            g = N[N.masuk == ok]
            fig.add_trace(go.Scatter(
                x=g.nowcast, y=g.p0_aktual, mode="markers", name=f"{nm} ({len(g)})",
                error_x=dict(type="data", array=g.nowcast_q90, color=col, thickness=.8, width=0),
                marker=dict(size=7, color=col, opacity=.8, line=dict(color="white", width=.8)),
                customdata=np.c_[g.nama_pendek, g.provinsi, g.p0_lalu],
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>P0 tahun lalu %{customdata[2]:.2f}%"
                              "<br>Nowcast %{x:.2f}% · resmi %{y:.2f}%<extra></extra>"))
        tema(fig, legend=True, l=46, r=10, t=6, b=40).update_layout(
            xaxis=dict(title="Nowcast SATRIA (%)", range=[0, mx]), yaxis=dict(title=f"P0 resmi {yr} (%)", range=[0, mx]),
            legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom"))
        tampil(fig, f"lb_sc_{yr}")
        sumber(SRC_BPS)
    with R:
        with st.container(key="c_lb_mae"):
            kepala("Galat rata-rata (MAE) per metode", "Poin persen; makin pendek makin baik. H0 = memakai P0 provinsi (Agustus); "
                   "H1 = setahun ke depan tanpa info provinsi.", ("BENCHMARK",))
            met = U.groupby("metode").mae.mean().sort_values().index.tolist()
            fig = go.Figure()
            for t, col in ((2025, CAT3[1]), (2026, CAT3[0])):
                v = [U[(U.metode == m) & (U.tahun == t)].mae.iloc[0] for m in met]
                fig.add_trace(go.Bar(y=met, x=v, orientation="h", name=f"Uji {t}", marker=dict(color=col, cornerradius=4),
                                     text=[angka(x, 2) for x in v], textposition="outside", cliponaxis=False,
                                     textfont=dict(size=10, color=INK), hovertemplate="%{y}<br>MAE %{x:.3f} poin<extra>" + str(t) + "</extra>"))
            tema(fig, legend=True, l=6, r=34, t=4, b=6).update_layout(
                barmode="group", bargap=.25, xaxis=dict(visible=False), yaxis=dict(autorange="reversed", tickfont=dict(size=10, color=INK)),
                legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom"))
            tampil(fig, "lb_mae", cfg={"displayModeBar": False, "scrollZoom": False})
        with st.container(key="t_lb_txt"):
            kepala("Membaca hasil deteksi dini", chips=("INTERPRETASI",))
            kf = [k for k in MB["konformal"] if k["metode"] == MB["terbaik_h0"] and k["tahun"] == yr][0]
            ag, ak = MB["agregat_nowcast"][str(yr)], MB["agregat_aktual"][str(yr)]
            sat_row = U[(U.metode == "H0 · Rasio + koreksi LightGBM + satelit") & (U.tahun == yr)]
            st.html(f"""<div class='txt'><ul>
<li><b>Pemenang: estimator rasio-provinsi</b> — P0 tahun lalu × (P0 provinsi kini ÷ tahun lalu): MAE <b>{angka(h0.loc[yr, 'mae'], 2)} poin</b>,
R² {angka(h0.loc[yr, 'r2'], 3)}, arah tepat {angka(100 * MB['arah_benar'][str(yr)], 0)}%.</li>
<li><b>Galat</b> terkecil di Jawa ({angka(kf['mae_pulau']['Jawa'], 2)}), terbesar di Papua ({angka(kf['mae_pulau']['Papua'], 2)});
cakupan interval 90%: {angka(100 * kf['cakupan'], 0)}%.</li>
<li><b>Temuan jujur:</b> koreksi ML + satelit tahunan <i>tidak</i> menurunkan galat ({angka(sat_row.mae.iloc[0], 2) if len(sat_row) else '–'});
satelit unggul memetakan <i>tingkat</i>, bukan perubahan tahunan yang halus.</li>
<li><b>Konsisten agregat:</b> P0 tertimbang nowcast {angka(ag, 2)}% vs resmi {angka(ak, 2)}%.</li></ul></div>""")


# ================================================================== C
def bagian_c(c):
    import json
    from .core import DATA
    AU = json.loads((DATA / "audit.json").read_text(encoding="utf-8"))
    MA = c["MA"]
    H = "(var(--B) - 9.375rem)"
    tinggi({"c_lc_perm": f"calc({H} * .5 - 0.3125rem)", "c_lc_up": f"calc({H} * .5 - 0.3125rem)",
            "c_lc_lc": f"calc({H} * .5 - 0.3125rem)", "c_lc_kal": f"calc({H} * .5 - 0.3125rem)", "t_lc_txt": f"calc{H}"})
    perm = np.array(AU["permutasi"])
    sd = np.std(AU["benih"])
    kpi_grid([
        ("Uji permutasi", f"p = {angka(AU['p_permutasi'], 3)}", f"R² asli {angka(AU['r2_asli'], 2)} vs acak maks {angka(perm.max(), 2)}", GOLD),
        ("Stabilitas 10 benih", f"{angka(np.mean(AU['benih']), 3)}<small> ± {angka(sd, 3)}</small>", "R² hampir tak berubah", NAVY),
        ("Plafon derau survei", f"R² ≤ {angka(AU['plafon_r2'], 3)}", "batas teoretis — model belum menyentuhnya", TEAL),
        ("Leave-one-island-out", f"ρ {angka(AU['lio_total']['rho'], 2)}", f"R² {angka(AU['lio_total']['r2'], 2)} — uji terberat", "#c34517"),
        ("Tanpa koordinat", f"R² {angka(MA['r2_tanpa_koordinat'], 2)}", "sumbangan efek struktural wilayah", "#6a4ce2"),
    ])
    A, B, C = st.columns([1, 1, 1.05])
    with A:
        with st.container(key="c_lc_perm"):
            kepala("Uji permutasi: apakah sinyalnya nyata?", "R² bila P0 diacak (30 kali) vs model asli.", ("Y-SCRAMBLING",))
            fig = go.Figure(go.Histogram(x=perm, nbinsx=12, marker=dict(color="#b8b6b0", line=dict(color="white", width=1)),
                                         name="P0 diacak", hovertemplate="R² %{x:.2f}: %{y} kali<extra></extra>"))
            fig.add_vline(x=AU["r2_asli"], line=dict(color="#c34517", width=3))
            fig.add_annotation(x=AU["r2_asli"], y=1, yref="paper", text=f"model asli<br>R² {angka(AU['r2_asli'], 2)}", showarrow=False,
                               xanchor="right", font=dict(size=11, color="#c34517"), align="right")
            tema(fig, l=36, r=10, t=6, b=34).update_layout(xaxis=dict(title="R² validasi silang", range=[-0.6, 0.9]), yaxis=dict(title="frekuensi"),
                                                          bargap=.05)
            tampil(fig, "lc_perm", cfg={"displayModeBar": False, "scrollZoom": False})
        with st.container(key="c_lc_lc"):
            kepala("Kurva belajar", "R² naik seiring bertambahnya wilayah latih — data lebih rinci (kecamatan/desa) berpotensi menaikkan akurasi.",
                   ("LEARNING CURVE",))
            kv = pd.DataFrame(AU["kurva"])
            fig = go.Figure(go.Scatter(x=kv.n_latih, y=kv.r2, mode="lines+markers", line=dict(color=NAVY, width=2.2),
                                       error_y=dict(type="data", array=kv.sd, color="#9aa3b2", thickness=1),
                                       marker=dict(size=8, color=NAVY), hovertemplate="%{x} wilayah latih: R² %{y:.3f}<extra></extra>"))
            tema(fig, l=40, r=10, t=6, b=34).update_layout(xaxis=dict(title="jumlah kab/kota latih"), yaxis=dict(title="R² uji", range=[0.3, 0.85]))
            tampil(fig, "lc_lc", cfg={"displayModeBar": False, "scrollZoom": False})
    with B:
        with st.container(key="c_lc_up"):
            kepala("Upaya menaikkan akurasi", "Semua dievaluasi out-of-fold (10-fold × 3) ke P0 2026.", ("EKSPERIMEN",))
            up = pd.DataFrame(AU["upaya"])
            ae = MA.get("alphaearth")
            if ae:
                up = pd.concat([up, pd.DataFrame([dict(upaya="AlphaEarth saja (tanpa fitur tim)", r2=ae["r2_saja"], rho=ae["rho_saja"]),
                                                  dict(upaya="21 fitur + AlphaEarth (stacking)", r2=ae["r2"], rho=ae["rho"])])])
            colr = [GOLD if "AlphaEarth" in u else "#257de0" for u in up.upaya]
            fig = go.Figure(go.Bar(y=up.upaya, x=up.r2, orientation="h", marker=dict(color=colr, cornerradius=4),
                                   text=[angka(v, 3) for v in up.r2], textposition="outside", cliponaxis=False, textfont=dict(size=10.5, color=INK),
                                   customdata=up.rho, hovertemplate="%{y}<br>R² %{x:.3f} · ρ %{customdata:.3f}<extra></extra>"))
            tema(fig, l=6, r=40, t=4, b=6).update_layout(xaxis=dict(visible=False, range=[0.55, 0.82]),
                                                         yaxis=dict(autorange="reversed", tickfont=dict(size=10, color=INK)), bargap=.3)
            tampil(fig, "lc_up", cfg={"displayModeBar": False, "scrollZoom": False})
        with st.container(key="c_lc_kal"):
            kepala("Kalibrasi per desil", "Rata-rata prediksi vs aktual; titik di diagonal = terkalibrasi.", ("KALIBRASI",))
            kl = pd.DataFrame(AU["kalibrasi"])
            mx = float(max(kl.pred.max(), kl.aktual.max())) * 1.08
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=[0, mx], y=[0, mx], mode="lines", line=dict(color="#9aa3b2", dash="dash", width=1.2), hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=kl.pred, y=kl.aktual, mode="markers+lines", line=dict(color=GOLD, width=2),
                                     marker=dict(size=9, color=GOLD, line=dict(color="white", width=1.5)),
                                     hovertemplate="desil prediksi %{x:.1f}% → aktual %{y:.1f}%<extra></extra>"))
            tema(fig, l=40, r=10, t=6, b=34).update_layout(xaxis=dict(title="P0 prediksi rata-rata (%)", range=[0, mx]),
                                                          yaxis=dict(title="P0 aktual rata-rata (%)", range=[0, mx]))
            tampil(fig, "lc_kal", cfg={"displayModeBar": False, "scrollZoom": False})
    with C, st.container(key="t_lc_txt"):
        kepala("Catatan audit (sudut pandang reviewer)", chips=("AUDIT",))
        lio = AU["lio"]
        rows = "".join(f"<tr><td>{g}</td><td class='n'>{v['n']}</td><td class='n'>{angka(v['mae'], 2)}</td><td class='n'>{angka(v['rho'], 2)}</td></tr>"
                       for g, v in sorted(lio.items(), key=lambda kv: -kv[1]['rho']))
        ae = MA.get("alphaearth")
        ae_li = (f"<li><b>Foundation model diuji.</b> Embedding AlphaEarth (Google DeepMind, 64 dim.) <i>saja</i> sudah R² {angka(ae['r2_saja'], 2)}; "
                 f"digabung → {angka(ae['r2'], 3)} (B) tetapi turun di A ({angka(ae['r2_A_dasar'], 2)} → {angka(ae['r2_A_gabung'], 2)}) "
                 f"→ tidak dipakai: informasi, bukan fitur, yang jadi batas.</li>") if ae else ""
        st.html(f"""<div class='txt'><ul>
<li><b>Bukan kebetulan:</b> 30 pengacakan P0 memberi R² maks {angka(perm.max(), 2)} vs asli {angka(AU['r2_asli'], 2)} (p {angka(AU['p_permutasi'], 3)}).</li>
<li><b>Bukan derau:</b> plafon R² {angka(AU['plafon_r2'], 3)}; sisa galat = kesejahteraan yang <i>tak tampak</i> dari orbit (pendidikan,
kesehatan, jaringan sosial) — satelit melengkapi survei, bukan menggantikan.</li>
<li><b>Mentok ±0,76:</b> tuning, logit, interaksi, ensembel, kriging hanya ±0,01.</li>
{ae_li}
<li><b>Batas generalisasi:</b> satu pulau disembunyikan → ρ {angka(AU['lio_total']['rho'], 2)}; kalibrasi ulang dengan sampel lokal.</li>
<li><b>Posisi ilmiah:</b> sejalan dengan Jean dkk. (2016, <i>Science</i>) & Yeh dkk. (2020, <i>Nature Communications</i>).</li></ul></div>
<div class='lbl'>Leave-one-island-out</div>
<table class='tbl one'><tr><th>Pulau disembunyikan</th><th class='n'>n</th><th class='n'>MAE</th><th class='n'>ρ</th></tr>{rows}</table>""")

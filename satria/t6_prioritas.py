# -*- coding: utf-8 -*-
"""Tab 6 — Prioritas & Rekomendasi: indeks multikriteria berbobot (interaktif), uji ketahanan, rekomendasi per tipologi."""
import numpy as np
import streamlit as st

from . import peta
from .core import NASIONAL, PRIOR_C, SRC_BPS, SRC_SAT, angka, kepala, pendek, sumber, tampil, tip_warna
from .style import tinggi


def render(c):
    D, F, MP, TIP = c["D"], c["F"], c["MP"], c["TIP"]
    tinggi({"t_q_bobot": "calc(var(--B) * .6 - 0.3125rem)", "c_q_map": "calc(var(--B) * .6 - 0.3125rem)", "t_q_tbl": "calc(var(--B) * .6 - 0.3125rem)",
            "t_q_rek": "calc(var(--B) * .4 - 0.3125rem)"})
    komp = MP["komponen"]
    A, B, C = st.columns([.85, 1.25, 1.15])
    with A, st.container(key="t_q_bobot"):
        kepala("Atur bobot prioritas", "Geser untuk mencerminkan sudut pandang kebijakan Anda; peta & daftar langsung dihitung ulang.",
               ("INTERAKTIF", "MCDA"))
        if st.button("Kembalikan bobot dasar", key="q_reset", icon=":material/restart_alt:", width="stretch"):
            for k in komp:
                st.session_state[f"w_{k}"] = int(round(100 * komp[k]["bobot"]))
            st.rerun()
        w = {}
        cs = st.columns(2)
        for i, (k, v) in enumerate(komp.items()):
            w[k] = cs[i % 2].slider(v["label"], 0, 50, int(round(100 * v["bobot"])), 5, key=f"w_{k}")
        tot = sum(w.values()) or 1
        st.html(f"<div class='src'>Bobot dinormalisasi (total {tot} → 100%). Komponen diubah ke peringkat persentil 0–100 agar sebanding.</div>")
    G = F.copy()
    G["skor"] = sum(G[f"pr_{k}"] * w[k] for k in komp) / tot
    G["rk"] = G.skor.rank(ascending=False, method="first").astype(int)
    # peringkat nasional (seluruh 514) untuk kelas
    Dn = D.copy()
    Dn["skor"] = sum(Dn[f"pr_{k}"] * w[k] for k in komp) / tot
    rk_nas = Dn.skor.rank(ascending=False, method="first").astype(int)
    G["rk_nas"] = G.kode_bps.map(dict(zip(Dn.kode_bps, rk_nas)))
    G["kelas"] = np.select([G.rk_nas <= 50, G.rk_nas <= 150, G.rk_nas <= 300], ["Sangat tinggi", "Tinggi", "Sedang"], "Rendah")
    with B, st.container(key="c_q_map"):
        kepala("Peta prioritas intervensi", "50 besar nasional = sangat tinggi · 51–150 tinggi · 151–300 sedang.",
               ("GEOSPASIAL", "SKOR LANGSUNG"))
        ct = G.kelas.value_counts()
        st.html("<div class='leg'>" + "".join(f"<span><i style='background:{w_}'></i>{k} <span style='color:#7a8699'>({int(ct.get(k, 0))})</span></span>"
                                              for k, w_ in PRIOR_C.items()) + "</div>")
        ket = ("Skor <b>" + G.skor.map(lambda v: angka(v, 1)) + "</b> · peringkat " + G.rk_nas.astype(str) + "/514<br>P0 2026 "
               + G.p0_2026.map(lambda v: angka(v)) + "% · " + G.tipologi)
        fig = peta.kategori(G, "kelas", PRIOR_C, ket.values, view=peta.pusat(G, W=640, H=430))
        tampil(fig, "q_map")
        sumber(SRC_BPS + " · " + SRC_SAT)
    with C, st.container(key="t_q_tbl"):
        kepala("11 prioritas teratas", "Rentang = peringkat 5–95% dari 5.000 simulasi bobot acak (Dirichlet). Daftar 514 lengkap: unduh CSV.",
               ("PERINGKAT", "UJI KETAHANAN"))
        T = G.nsmallest(11, "rk")
        mx = T.skor.max()
        tw = tip_warna(TIP)
        rows = "".join(
            f"<tr title='{r.provinsi} · {r.tipologi} · peluang masuk 50 besar {angka(100 * r.peluang_top50, 0)}%'>"
            f"<td class='n'>{int(r.rk_nas)}</td><td><b>{pendek(r.nama)}</b></td>"
            f"<td class='n'>{angka(r.p0_2026, 1)}%</td><td class='n'>{angka(r.miskin_jiwa_2026 / 1000, 0)}rb</td>"
            f"<td style='width:22%'><div class='bar'><i style='width:{100 * r.skor / mx:.0f}%;background:#c34517'></i></div></td>"
            f"<td class='n mut'>{r.rentang_peringkat_lo}–{r.rentang_peringkat_hi}</td>"
            f"<td><i class='dot' style='background:{tw[r.tipologi]}'></i>{r.tipologi.split(' ')[0]}</td></tr>"
            for r in T.itertuples())
        st.html(f"<table class='tbl one'><tr><th class='n'>#</th><th>Kab/kota</th><th class='n'>P0</th><th class='n'>Miskin</th>"
                f"<th>Skor</th><th class='n'>Rentang</th><th>Tipologi</th></tr>{rows}</table>")
        csv = G.sort_values("rk")[["rk_nas", "kode_bps", "nama", "provinsi", "pulau", "p0_2026", "miskin_jiwa_2026", "p0_satelit",
                                   "status_satelit", "tipologi", "skor", "kelas", "peluang_top50", "proyeksi_2027"]]
        st.download_button("Unduh daftar prioritas (CSV)", csv.to_csv(index=False).encode("utf-8"), "SATRIA_prioritas_kabkota.csv",
                           "text/csv", key="q_dl", icon=":material/download:", width="stretch")
    with st.container(key="t_q_rek"):
        kepala("Rekomendasi berbasis hasil — paket intervensi per tipologi",
               "Setiap paket menjawab pendorong kemiskinan yang ditemukan model (SHAP), bukan resep seragam.", ("SOLUSI",))
        cols = st.columns(4)
        for i, (nm, col) in enumerate(tw.items()):
            s = TIP["statistik"][str(i)]
            n_hi = int(((G.tipologi == nm) & (G.kelas == "Sangat tinggi")).sum())
            items = "".join(f"<li>{x}</li>" for x in TIP["rekom"][str(i)])
            cols[i].html(f"""<div class='rek'><h4><i style='background:{col}'></i>{nm}</h4>
<p class='mut'>{s['n']} kab/kota · {angka(s['miskin_juta'], 2)} juta miskin · {n_hi} prioritas sangat tinggi</p><ul>{items}</ul></div>""")
        ts = D[D.status_satelit == "Lebih miskin dari citra satelit"].sort_values("z_residual", ascending=False)
        cols[3].html(f"""<div class='rek' style='border-color:#f5b83d;background:#fffaf0'><h4><i style='background:#c34517'></i>Lintas tipologi</h4>
<p class='mut'>berlaku untuk seluruh 514 kab/kota</p><ul>
<li><b>Radar tahunan:</b> nowcast SATRIA tiap Agustus → alokasi {NASIONAL['jeda_hari']} hari lebih awal.</li>
<li><b>Verifikasi {len(ts)} wilayah tersembunyi</b> (mis. {", ".join(pendek(x) for x in ts.nama.head(2))}).</li>
<li><b>Survei tambahan</b> di wilayah dengan interval terlebar.</li>
<li><b>Koordinasi lintas kabupaten</b> di {int((D.lisa == 'Kantong miskin (HH)').sum())} kantong miskin (LISA).</li></ul></div>""")

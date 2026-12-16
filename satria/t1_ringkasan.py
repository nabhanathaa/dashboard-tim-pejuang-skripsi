# -*- coding: utf-8 -*-
"""Tab 1 — Ringkasan: KPI, peta utama (aktual / dari satelit / selisih), temuan & rekomendasi kunci."""
import numpy as np
import streamlit as st

from . import peta
from .core import (GOLD, NASIONAL, NAVY, RED, SEQ, SRC_BPS, SRC_SAT, TEAL, angka, insight, kepala, kpi_grid, pendek, pilih, sumber,
                   tampil)
from .style import tinggi

P0_EDGES = [5, 10, 15, 20, 30]


def _m(MA, sk):
    return next(m for m in MA["model"] if m["skenario"] == sk and m["model"] == (MA["terbaik"] if sk == "B" else "Ensembel RF + LightGBM"))


def temuan(D, F, MA, MB, TIP=None):
    best, a = _m(MA, "B"), _m(MA, "A")
    h0 = [u for u in MB["uji"] if u["metode"] == MB["terbaik_h0"]]
    mae26 = next(u["mae"] for u in h0 if u["tahun"] == 2026)
    ab = MB["arah_benar"]["2026"] * 100
    tersembunyi = D[D.status_satelit == "Lebih miskin dari citra satelit"].sort_values("z_residual", ascending=False)
    contoh = ", ".join(pendek(n) for n in tersembunyi.nama.head(2))
    hh = D[D.lisa == "Kantong miskin (HH)"]
    pulau_hh = hh.pulau.value_counts()
    out = [
        f"<b>Kemiskinan terbaca dari orbit.</b> Tanpa data survei, citra satelit menjelaskan <b>{angka(100 * best['r2'], 0)}%</b> "
        f"variasi P0 kab/kota (ρ {angka(best['rho'], 2)}); provinsi yang tak pernah dilihat model pun {angka(100 * a['r2'], 0)}%.",
        f"<b>Deteksi dini {NASIONAL['jeda_hari']} hari.</b> Nowcast menebak P0 kab/kota 2026 dengan galat <b>{angka(mae26, 2)} poin</b> "
        f"sebelum rilis resmi {NASIONAL['rilis_kab']}; arah perubahan tepat {angka(ab, 0)}%.",
        f"<b>{len(tersembunyi)} wilayah lebih miskin dari tampak fisiknya</b> (mis. {contoh}) — kandidat verifikasi lapangan.",
        f"<b>Kemiskinan mengelompok.</b> Moran's I {angka(MA['moran']['I_p0'], 2)}; {len(hh)} kab/kota membentuk kantong miskin, "
        f"{pulau_hh.iloc[0]} di antaranya di {pulau_hh.index[0]} — intervensi perlu lintas kabupaten.",
    ]
    if TIP:
        cov = 100 * D.nlargest(50, "p0_2026").miskin_jiwa_2026.sum() / D.miskin_jiwa_2026.sum()
        out.append(f"<b>Paradoks penargetan.</b> <b>{angka(100 * TIP['statistik']['2']['pangsa_miskin'], 0)}%</b> orang miskin tinggal "
                   f"di wilayah “terang”; 50 wilayah ber-P0 tertinggi hanya memuat {angka(cov, 0)}% orang miskin.")
    return out


def render(c):
    D, F, MA, MB, MP, TIP = c["D"], c["F"], c["MA"], c["MB"], c["MP"], c["TIP"]
    tinggi({"c_r_map": "calc(var(--B) - 6.5rem)", "t_r_ins": "calc((var(--B) - 6.5rem) * .64 - 0.3125rem)",
            "t_r_rek": "calc((var(--B) - 6.5rem) * .36 - 0.3125rem)"})
    best, a = _m(MA, "B"), _m(MA, "A")
    h0 = {u["tahun"]: u for u in MB["uji"] if u["metode"] == MB["terbaik_h0"]}
    n20 = int((F.p0_2026 >= 20).sum())
    tip_t = TIP["statistik"]["2"]
    kpi_grid([
        ("Jeda data kab/kota", f"8<small> bulan</small>", f"SATRIA memangkas {NASIONAL['jeda_hari']} hari", "#c34517"),
        ("P0 nasional Maret 2026", f"{angka(NASIONAL['p0_maret_2026'])}<small>%</small>",
         f"{angka(NASIONAL['miskin_juta_2026'])} juta jiwa · BPS", "#992e01"),
        ("Kab/kota P0 ≥ 20%", f"{n20}", f"rentang {angka(F.p0_2026.min())}–{angka(F.p0_2026.max())}% (2026)", "#6e1d00"),
        ("Akurasi peta satelit", f"R² {angka(best['r2'], 2)}", f"validasi silang · ρ {angka(best['rho'], 2)} · permutasi p<0,05", GOLD),
        ("Galat deteksi dini 2026", f"{angka(h0[2026]['mae'], 2)}<small> poin</small>", "uji out-of-time · arah tepat 90%", TEAL),
        ("Miskin di wilayah “terang”", f"{angka(100 * tip_t['pangsa_miskin'], 0)}<small>%</small>",
         f"{angka(tip_t['miskin_juta'], 1)} juta jiwa · tak tertangkap P0 tinggi", "#1f5fbf"),
    ])
    L, R = st.columns([1.62, 1])
    with L, st.container(key="c_r_map"):
        a, b = st.columns([1.5, 1.6], vertical_alignment="center")
        with a:
            kepala("Peta kemiskinan kabupaten/kota", chips=("GEOSPASIAL", "514 WILAYAH"))
        lap = pilih(b, "Lapisan", ["P0 resmi 2026", "Perkiraan satelit", "Selisih"], "P0 resmi 2026", "r_lap",
                    label_visibility="collapsed")
        if lap == "Selisih":
            ket = ("Resmi <b>" + F.p0_2026.map(lambda v: angka(v)) + "%</b> · satelit " + F.p0_satelit.map(lambda v: angka(v))
                   + "%<br>Selisih <b>" + F.residual.map(lambda v: angka(v, 1, True)) + " poin</b> · " + F.status_satelit)
            fig = peta.divergen(F, "residual", 8, ket.values, title="poin persen<br>+ lebih miskin<br>dari citra")
            st.html("<div class='ks'>Merah = <b>lebih miskin</b> daripada yang diperkirakan citra satelit (kemiskinan tersembunyi); "
                    "biru = lebih sejahtera daripada kondisi fisiknya.</div>")
        else:
            col = "p0_2026" if lap.startswith("P0") else "p0_satelit"
            idx, labels = peta.ambang(F[col], P0_EDGES)
            ket = ("P0 resmi 2026: <b>" + F.p0_2026.map(lambda v: angka(v)) + "%</b><br>Perkiraan satelit: "
                   + F.p0_satelit.map(lambda v: angka(v)) + "% (90%: " + F.lo90.map(lambda v: angka(v, 1)) + "–"
                   + F.hi90.map(lambda v: angka(v, 1)) + ")")
            fig = peta.kelas(F, idx, labels, SEQ[1:], ket.values, title="P0 (%)")
            st.html("<div class='ks'>" + ("Persentase penduduk miskin Maret 2026 menurut BPS." if col == "p0_2026" else
                    "Perkiraan P0 <b>hanya dari citra satelit</b> — setiap wilayah diprediksi oleh model yang tidak melihat "
                    "provinsinya saat dilatih.") + "</div>")
        tampil(fig, "r_map")
        sumber(SRC_BPS + " · " + SRC_SAT)
    with R:
        with st.container(key="t_r_ins"):
            kepala("Temuan utama", chips=("INSIGHT",))
            insight(temuan(D, F, MA, MB, TIP))
        with st.container(key="t_r_rek"):
            kepala("Rekomendasi kunci", chips=("SOLUSI",))
            top = F.nsmallest(3, "peringkat")
            st.html(f"""<div class='txt'><ol>
<li><b>Radar dini tiap Agustus:</b> siapkan alokasi bansos/DAK {NASIONAL['jeda_hari']} hari sebelum angka kab/kota resmi terbit.</li>
<li><b>Fokus {int((F.kelas_prioritas == 'Sangat tinggi').sum())} wilayah prioritas sangat tinggi</b>
    (mis. {", ".join(pendek(n) for n in top.nama[:2])}) dengan paket sesuai tipologinya.</li>
<li><b>Verifikasi lapangan</b> wilayah “kemiskinan tersembunyi” — penargetan berbasis wilayah saja berisiko meleset.</li></ol></div>""")

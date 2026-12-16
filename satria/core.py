# -*- coding: utf-8 -*-
"""SATRIA — konstanta, palet, utilitas grafik, pemuatan data, dan generator narasi berbasis data."""
import base64
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# ============================================================== identitas & warna
NAVY, NAVY2, ROYAL, GOLD, TEAL = "#07142f", "#0f2a5c", "#1f5fbf", "#f5b83d", "#14b8a6"
INK, INK2, MUTED, GRID, LINE = "#121c30", "#46546b", "#7a8699", "#e9edf3", "#dbe2ec"
FONT = "Plus Jakarta Sans, Inter, Segoe UI, system-ui, sans-serif"

# sekuensial satu hue (merah-jingga, OKLCH h≈38°, kecerahan menurun monoton) → besaran kemiskinan
SEQ = ["#ffebe4", "#fbc2b0", "#f29578", "#e26943", "#c34517", "#992e01", "#6e1d00"]
SEQ_CS = [[i / (len(SEQ) - 1), c] for i, c in enumerate(SEQ)]
SEQ5 = ["#fbc2b0", "#f29578", "#e26943", "#c34517", "#6e1d00"]
# divergen biru ↔ merah, titik tengah abu netral
DIV = [[0, "#1757ac"], [.25, "#84b9f3"], [.5, "#efefef"], [.75, "#f29578"], [1, "#b42318"]]
BLUE, RED, GRAY = "#257de0", "#d0421b", "#c9c8c3"
# kategori (maks. 3 slot pada peta — lolos validator CVD semua-pasangan)
CAT3 = ["#257de0", "#f47230", "#00b894"]
STATUS_C = {"Lebih miskin dari citra satelit": "#c34517", "Sesuai citra satelit": "#d9d6cf",
            "Lebih sejahtera dari citra satelit": "#1757ac"}
LISA_C = {"Kantong miskin (HH)": "#b42318", "Pulau miskin di tengah sejahtera (HL)": "#f29578",
          "Pulau sejahtera di tengah miskin (LH)": "#84b9f3", "Kantong sejahtera (LL)": "#1757ac", "Tidak signifikan": "#ebe9e4"}
PRIOR_C = {"Sangat tinggi": "#992e01", "Tinggi": "#e26943", "Sedang": "#fbc2b0", "Rendah": "#ebe9e4"}
PULAU = ["Sumatera", "Jawa", "Bali-Nusa Tenggara", "Kalimantan", "Sulawesi", "Maluku", "Papua"]
KEL_C = {"Cahaya malam": "#f2a600", "Akses & layanan": "#ec4647", "Bentang alam": "#008a17",
         "Permukiman": "#257de0", "Iklim & vegetasi": "#00b894", "Lokasi": "#6a4ce2"}
GEO_KAB, GEO_PROV = "app/static/kabkota.geojson", "app/static/provinsi.geojson"

# fakta resmi (dikutip, bukan dihitung)
NASIONAL = dict(p0_maret_2026=8.07, miskin_juta_2026=22.93, rilis_nasional="5 Agustus 2026",
                rilis_kab="30 November 2026", jeda_hari=117)
SRC_BPS = "Sumber: BPS — Persentase Penduduk Miskin (P0) menurut Kab/Kota 2019–2026 (tabel 621, diperbarui 30 Nov 2026)"
SRC_SAT = ("Sumber citra: NOAA/EOG VIIRS · Oxford MAP · JRC GHSL · ESA WorldCover · MODIS · CHIRPS · Sentinel-5P · SRTM "
           "(via Google Earth Engine)")


# ============================================================== utilitas format
def angka(x, d=2, tanda=False):
    """Format Indonesia: 1.234,56"""
    try:
        if x is None or np.isnan(float(x)):
            return "–"
    except (TypeError, ValueError):
        return str(x)
    t = f"{x:+,.{d}f}" if tanda else f"{x:,.{d}f}"
    return t.replace(",", "_").replace(".", ",").replace("_", ".")


def kecil(s):
    """huruf awal kecil kecuali singkatan (NDVI, NO₂, P0)"""
    return s if (len(s) > 1 and (s[1].isupper() or not s[1].isalpha())) else s[:1].lower() + s[1:]


def pendek(n):
    return str(n).replace("Kabupaten ", "Kab. ")


def rgba(h, a):
    return f"rgba({int(h[1:3], 16)},{int(h[3:5], 16)},{int(h[5:7], 16)},{a})"


def pusat(D, W=900, H=560, pad=1.2):
    """pusat & zoom agar SELURUH wilayah terfilter tampil (titik representatif + margin untuk luas poligon)"""
    lo0, lo1 = D.lon.min() - pad, D.lon.max() + pad
    la0, la1 = D.lat.min() - pad, D.lat.max() + pad
    z = min(np.log2(W * 360 / (512 * (lo1 - lo0))), np.log2(H * 360 / (512 * (la1 - la0))))
    return dict(center=dict(lat=float((la0 + la1) / 2), lon=float((lo0 + lo1) / 2)), zoom=float(np.clip(z - .15, 2, 8)))


def tema(fig, legend=False, l=8, r=8, t=8, b=8):
    fig.update_layout(height=None, autosize=True, margin=dict(l=l, r=r, t=t, b=b), separators=",.",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family=FONT, size=11.5, color=INK2),
                      hoverlabel=dict(bgcolor="white", bordercolor=LINE, font=dict(family=FONT, size=12, color=INK)),
                      showlegend=legend, legend=dict(font=dict(size=11, color=INK2), bgcolor="rgba(255,255,255,.85)", title=None))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor="#c2c2c2", title_font=dict(size=11.5, color=INK2),
                     tickfont=dict(size=10.5, color=INK2))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor="#c2c2c2", title_font=dict(size=11.5, color=INK2),
                     tickfont=dict(size=10.5, color=INK2))
    return fig


def step_cs(colors):
    n = len(colors)
    cs = []
    for i, c in enumerate(colors):
        cs += [[i / n, c], [(i + 1) / n, c]]
    return cs


def cbar(title="", **kw):
    d = dict(thickness=11, len=.55, x=.01, xanchor="left", y=.03, yanchor="bottom", bgcolor="rgba(255,255,255,.92)",
             outlinewidth=0, tickfont=dict(size=10.5, color=INK), title=dict(text=title, font=dict(size=10.5, color=INK2), side="top"))
    d.update(kw)
    return d


def tip_warna(TIP):
    """tipologi id 0,1,2 → oranye, aqua, biru (urutan tetap; lolos uji CVD semua-pasangan)"""
    return dict(zip([TIP["nama"][str(i)] for i in range(3)], [CAT3[1], CAT3[2], CAT3[0]]))


def tampil(fig, key, cfg=None, h="stretch", **kw):
    conf = {"displaylogo": False, "responsive": True, "scrollZoom": True,
            "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d"] if not kw.get("on_select") else []}
    conf.update(cfg or {})
    return st.plotly_chart(fig, key=key, height=h, config=conf, **kw)


def kepala(judul, sub="", chips=()):
    ch = "".join(f"<span class='chip'>{c}</span>" for c in chips)
    st.html(f"<div class='kh'><div class='kt'>{judul}</div><div class='chips'>{ch}</div></div>"
            + (f"<div class='ks'>{sub}</div>" if sub else ""))


def sumber(teks=SRC_BPS):
    st.html(f"<div class='src'>{teks}</div>")


def kpi_grid(items, cols=None):
    """items: (label, nilai, keterangan, warna aksen)"""
    h = "".join(f"<div class='kpi' style='--ac:{c}'><div class='kl'>{a}</div><div class='kv'>{b}</div><div class='kd'>{d}</div></div>"
                for a, b, d, c in items)
    st.html(f"<div class='kpis' style='grid-template-columns:repeat({cols or len(items)},minmax(0,1fr))'>{h}</div>")


def insight(items):
    st.html("".join(f"<div class='ins'><div class='no'>{i}</div><div class='txt'>{t}</div></div>" for i, t in enumerate(items, 1)))


@st.cache_data
def b64(path):
    return base64.b64encode((ROOT / path).read_bytes()).decode()


# ============================================================== data
@st.cache_data(show_spinner="Memuat data SATRIA…")
def muat():
    K = pd.read_parquet(DATA / "kab.parquet")
    A = pd.read_parquet(DATA / "satelit_pred.parquet")
    PRI = pd.read_parquet(DATA / "prioritas.parquet")
    PR = pd.read_parquet(DATA / "proyeksi2027.parquet")
    NC = pd.read_parquet(DATA / "nowcast.parquet")
    SH = pd.read_parquet(DATA / "shap.parquet")
    XF = pd.read_parquet(DATA / "fitur_A.parquet")
    MA = json.loads((DATA / "model_satelit.json").read_text(encoding="utf-8"))
    MB = json.loads((DATA / "model_nowcast.json").read_text(encoding="utf-8"))
    MP = json.loads((DATA / "prioritas.json").read_text(encoding="utf-8"))
    TIP = json.loads((DATA / "tipologi.json").read_text(encoding="utf-8"))
    D = K.merge(A, on="kode_bps").merge(PRI, on="kode_bps").merge(PR[["kode_bps", "proyeksi_2027", "lo90", "hi90", "delta"]]
                                                                   .rename(columns={"lo90": "pr_lo", "hi90": "pr_hi", "delta": "pr_delta"}), on="kode_bps")
    nc26 = NC[NC.tahun == 2026].set_index("kode_bps")
    D["nowcast_2026"] = D.kode_bps.map(nc26.nowcast)
    D["nowcast_q90"] = D.kode_bps.map(nc26.nowcast_q90)
    D["tipologi"] = D.tipologi_id.map(lambda i: TIP["nama"][str(i)])
    D["kode_bps"] = D.kode_bps.astype(int)
    D["kode_str"] = D.kode_bps.astype(str)
    D["kode_prov_str"] = D.kode_prov.astype(str)
    D["lebar_pi"] = D.hi90 - D.lo90
    for c in ["p0_2019", "p0_2026"]:
        D[c] = D[c].astype(float)
    D["turun_19_26"] = D.p0_2019 - D.p0_2026
    # panel panjang P0
    yrs = list(range(2019, 2027))
    L = D[["kode_bps", "nama", "provinsi", "pulau"] + [f"p0_{t}" for t in yrs]].melt(
        id_vars=["kode_bps", "nama", "provinsi", "pulau"], var_name="tahun", value_name="p0")
    L["tahun"] = L.tahun.str[3:].astype(int)
    SH = SH.set_index("kode_bps").loc[D.kode_bps].reset_index()
    XF = XF.set_index("kode_bps").loc[D.kode_bps].reset_index()
    return D, L, NC, SH, XF, MA, MB, MP, TIP


# ============================================================== narasi "Asisten SATRIA" (berbasis aturan, tanpa model bahasa)
def narasi(r, D, SH, MA, TIP, LABEL):
    """Merangkai paragraf dari angka-angka yang SUDAH dihitung. Tidak ada angka yang dikarang."""
    nm, prov = pendek(r.nama), r.provinsi
    rank_nas = int((D.p0_2026 > r.p0_2026).sum() + 1)
    prov_D = D[D.provinsi == prov]
    rank_prov = int((prov_D.p0_2026 > r.p0_2026).sum() + 1)
    arah = "turun" if r.p0_2026 < r.p0_2019 else "naik"
    s = []
    s.append(f"<b>{nm}</b> ({prov}) mencatat tingkat kemiskinan <b>{angka(r.p0_2026)}%</b> pada Maret 2026 — "
             f"peringkat <b>{rank_nas}</b> dari 514 kab/kota (makin kecil = makin miskin) dan ke-{rank_prov} dari "
             f"{len(prov_D)} di provinsinya. Sejak 2019 angkanya {arah} <b>{angka(abs(r.p0_2019 - r.p0_2026))} poin</b> "
             f"(dari {angka(r.p0_2019)}%).")
    st_ = r.status_satelit
    if st_ == "Lebih miskin dari citra satelit":
        s.append(f"Citra satelit memperkirakan P0 hanya <b>{angka(r.p0_satelit)}%</b> (rentang 90%: {angka(r.lo90)}–{angka(r.hi90)}%). "
                 f"Kenyataannya lebih tinggi — tanda <b>kemiskinan yang tidak tampak dari luar angkasa</b>: kondisi fisik wilayah "
                 f"(cahaya, akses, permukiman) tergolong baik, tetapi kesejahteraan penduduknya tertinggal.")
    elif st_ == "Lebih sejahtera dari citra satelit":
        s.append(f"Citra satelit memperkirakan P0 <b>{angka(r.p0_satelit)}%</b>, lebih tinggi dari kenyataan — wilayah ini "
                 f"<b>lebih tangguh daripada yang terlihat</b> dari kondisi fisiknya; praktik baiknya layak dipelajari.")
    else:
        s.append(f"Perkiraan dari citra satelit (<b>{angka(r.p0_satelit)}%</b>, rentang 90%: {angka(r.lo90)}–{angka(r.hi90)}%) "
                 f"selaras dengan angka resmi — kondisi fisik wilayah menjelaskan tingkat kemiskinannya dengan baik.")
    sh = SH[SH.kode_bps == r.kode_bps].drop(columns="kode_bps").iloc[0]
    sh = sh.drop([c for c in ["lat", "lon"] if c in sh.index])
    up = sh.sort_values(ascending=False).head(2)
    dn = sh.sort_values().head(1)
    f_up = " dan ".join(f"{kecil(LABEL[c][0])} (+{angka(v, 1)} poin)" for c, v in up.items() if v > 0.05)
    f_dn = ", ".join(f"{kecil(LABEL[c][0])} ({angka(v, 1)} poin)" for c, v in dn.items() if v < -0.05)
    if f_up:
        s.append(f"Faktor yang paling <b>menaikkan</b> perkiraan kemiskinannya: {f_up}" + (f"; yang paling menahan: {f_dn}." if f_dn else "."))
    s.append(f"Wilayah ini masuk tipologi <b>{r.tipologi}</b> dan kelas prioritas <b>{r.kelas_prioritas}</b> "
             f"(peringkat {int(r.peringkat)} dari 514; rentang {int(r.rentang_peringkat_lo)}–{int(r.rentang_peringkat_hi)} pada 5.000 "
             f"simulasi bobot, peluang masuk 50 besar {angka(100 * r.peluang_top50, 0)}%).")
    s.append(f"Proyeksi indikatif Maret 2027: <b>{angka(r.proyeksi_2027)}%</b> (rentang 90%: {angka(r.pr_lo)}–{angka(r.pr_hi)}%).")
    return " ".join(s)


def pilih(wadah, label, opsi, default, key, **kw):
    """segmented_control yang tidak bisa 'kosong' (klik ulang opsi aktif = tetap)."""
    prev = f"_{key}_prev"

    def _jaga():
        if st.session_state.get(key) is None:
            st.session_state[key] = st.session_state.get(prev, default)
    v = wadah.segmented_control(label, opsi, default=default, key=key, on_change=_jaga, **kw)
    v = default if v is None else v
    st.session_state[prev] = v
    return v

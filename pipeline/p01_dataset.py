# -*- coding: utf-8 -*-
"""
Tahap 1 — Integrasi data SATRIA.
Masukan : P0 kab/kota & provinsi 2019–2026 (BPS, tabel dinamis 621), data UAS Visdat (BPS 2024 + VIIRS VNL),
          fitur Google Earth Engine (opsional: raw/gee/*.csv).
Keluaran: app/data/kab.parquet (1 baris/kab), app/data/panel.parquet (kab × tahun), app/data/prov.parquet
"""
import numpy as np
import pandas as pd

from common import GEE, INDUK, OUT, PROV_PAPUA, RAW, TAHUN, UAS

# ------------------------------------------------------------------ dasar wilayah (UAS Visdat, BPS 2024)
m = pd.read_csv(UAS / "kabkota_analisis.csv").sort_values("kode_bps").reset_index(drop=True)
base = m[["kode_bps", "kode_kemendagri", "nama", "jenis", "provinsi", "kode_prov", "pulau", "lon", "lat", "luas_km2",
          "penduduk_2024", "kepadatan", "ipm", "pdrb_kapita_ribu", "laju_pdrb_pct", "ikk", "p1", "p2", "gk", "miskin_ribu",
          "rad_sum_2020", "rad_sum_2024", "rad_mean_2024", "lit_share_2024", "cfcvg_mean_2024",
          "cahaya_pk", "pct_menyala", "pertumbuhan_cahaya"]].copy()
base["nama_pendek"] = base.nama.str.replace("Kabupaten ", "Kab. ", regex=False)
base["is_kota"] = (base.jenis == "Kota").astype(int)

# ------------------------------------------------------------------ P0 panel (BPS)
p0 = pd.read_csv(RAW / "p0_kabkota_2019_2026.csv")
pv = pd.read_csv(RAW / "p0_provinsi_2019_2026.csv")
kab = base.merge(p0.drop(columns="nama_bps"), on="kode_bps", how="left")
assert kab[[f"p0_{t}" for t in TAHUN]].notna().all().all(), "P0 kab/kota ada yang kosong"

# P0 provinsi efektif: provinsi baru (pemekaran 2022) memakai provinsi induk sebelum 2024
pvi = pv.set_index("kode_prov")
for t in TAHUN:
    def prov_val(k, t=t):
        v = pvi.loc[k, f"p0_{t}"]
        if np.isnan(v) and k in INDUK:
            v = pvi.loc[INDUK[k], f"p0_{t}"]
        return v
    kab[f"p0prov_{t}"] = kab.kode_prov.map(lambda k: prov_val(k))
# perubahan definisi provinsi Papua 2023→2024 → selisih provinsi tidak sebanding
kab["papua_redef"] = kab.kode_prov.isin(PROV_PAPUA).astype(int)

# ------------------------------------------------------------------ fitur GEE (opsional)
def baca(nama):
    f = GEE / nama
    return pd.read_csv(f) if f.exists() else None

g_stat, g_pan, g_vir = baca("satria_statis_514.csv"), baca("satria_panel_2019_2026.csv"), baca("satria_viirs_bulanan.csv")
if g_stat is not None:
    g_stat = g_stat.rename(columns={"acc_kota_mean_mean": "acc_kota_mean"})
    kab = kab.merge(g_stat, on="kode_bps", how="left")
    kab["built_growth"] = 100 * (np.log(kab.built_2025 + 1e-4) - np.log(kab.built_2020 + 1e-4))
    print("GEE statis:", g_stat.shape)

panel = kab[["kode_bps", "kode_prov", "pulau", "is_kota", "papua_redef"]].merge(pd.DataFrame({"tahun": TAHUN}), how="cross")
panel["p0"] = [kab.set_index("kode_bps").at[k, f"p0_{t}"] for k, t in zip(panel.kode_bps, panel.tahun)]
panel["p0prov"] = [kab.set_index("kode_bps").at[k, f"p0prov_{t}"] for k, t in zip(panel.kode_bps, panel.tahun)]
if g_pan is not None:
    panel = panel.merge(g_pan.drop(columns=[c for c in ["hari_hujan_tersedia"] if c in g_pan]), on=["kode_bps", "tahun"], how="left")
    print("GEE panel:", g_pan.shape)
if g_vir is not None:
    v = g_vir.rename(columns={"rad_sum": "vr_sum", "rad_mean": "vr_mean", "lit_mean": "vr_lit",
                              "rad_q1_sum": "vr_q1_sum", "rad_q1_mean": "vr_q1_mean"})
    panel = panel.merge(v[["kode_bps", "tahun", "n_bulan", "vr_sum", "vr_mean", "vr_lit", "vr_q1_sum", "vr_q1_mean"]],
                        on=["kode_bps", "tahun"], how="left")
    print("GEE VIIRS bulanan:", g_vir.shape)
panel = panel.sort_values(["kode_bps", "tahun"]).reset_index(drop=True)

# ------------------------------------------------------------------ provinsi
prov = pv.copy()
prov = prov.merge(kab.groupby("kode_prov").agg(pulau=("pulau", "first"), n_kab=("kode_bps", "size"),
                                                penduduk_2024=("penduduk_2024", "sum")).reset_index(), on="kode_prov")

kab.to_parquet(OUT / "kab.parquet", index=False)
panel.to_parquet(OUT / "panel.parquet", index=False)
prov.to_parquet(OUT / "prov.parquet", index=False)
print("kab", kab.shape, "panel", panel.shape, "prov", prov.shape)

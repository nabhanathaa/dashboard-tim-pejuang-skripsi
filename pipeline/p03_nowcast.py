# -*- coding: utf-8 -*-
"""
Tahap 3 — Track B: "Deteksi dini" P0 kab/kota sebelum rilis resmi.

Linimasa informasi (siklus Susenas Maret tahun t):
  · Agustus t  : BPS merilis P0 PROVINSI Maret t           → horizon H0 "nowcast" (±4 bulan lebih awal)
  · 30 Nov t   : BPS merilis P0 KAB/KOTA Maret t            → kebenaran (ground truth)
  · sebelum t  : hanya P0 kab/kota s.d. t−1 + citra satelit → horizon H1 "forecast 1 tahun"

Uji jujur (out-of-time): model dilatih HANYA dengan tahun < t, lalu diuji pada t = 2025 dan t = 2026.
"""
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd

from common import OUT, SEED, metrik, simpan_json

warnings.filterwarnings("ignore")
P = pd.read_parquet(OUT / "panel.parquet").sort_values(["kode_bps", "tahun"]).reset_index(drop=True)
K = pd.read_parquet(OUT / "kab.parquet")
SAT = "vr_sum" in P.columns
g = P.groupby("kode_bps")
for L in (1, 2, 3):
    P[f"p0_l{L}"] = g.p0.shift(L)
P["pv_l1"] = g.p0prov.shift(1)
P["d"] = P.p0 - P.p0_l1
P["d_l1"] = P.groupby("kode_bps").d.shift(1)
P["d_l2"] = P.groupby("kode_bps").d.shift(2)
redef = (P.papua_redef == 1) & (P.tahun == 2024)          # definisi provinsi Papua berubah
P["rprov"] = np.where(redef, np.nan, P.p0prov / P.pv_l1)
P["dprov"] = np.where(redef, np.nan, P.p0prov - P.pv_l1)
P["gap"] = P.p0_l1 - P.pv_l1
P["pulau_c"] = P.pulau.astype("category").cat.codes
P["est_rasio"] = np.where(P.rprov.notna(), P.p0_l1 * P.rprov, P.p0_l1)   # estimator sintetis rasio-provinsi

SAT_F = []
if SAT:
    gs = P.groupby("kode_bps")
    P["dl_cahaya"] = np.log1p(P.vr_sum) - np.log1p(gs.vr_sum.shift(1))
    P["dl_cahaya_q1"] = np.log1p(P.vr_q1_sum) - np.log1p(gs.vr_q1_sum.shift(1))
    P["d_ndvi"] = P.ndvi - gs.ndvi.shift(1)
    P["anom_hujan"] = P.hujan_mm / P.groupby("kode_bps").hujan_mm.transform("mean") - 1
    P["d_no2"] = P.no2_umol - gs.no2_umol.shift(1)
    P["d_lst"] = P.lst_siang - gs.lst_siang.shift(1)
    SAT_F = ["dl_cahaya", "dl_cahaya_q1", "d_ndvi", "anom_hujan", "d_no2", "d_lst"]
    for c in SAT_F:                                   # nilai tahun sebelumnya untuk horizon H1
        P[c + "_l1"] = P.groupby("kode_bps")[c].shift(1)

F_H0 = ["rprov", "dprov", "p0_l1", "gap", "d_l1", "d_l2", "is_kota", "pulau_c", "pv_l1"]
F_H1 = ["p0_l1", "p0_l2", "d_l1", "d_l2", "is_kota", "pulau_c", "pv_l1"]
PAR = dict(n_estimators=500, learning_rate=0.03, num_leaves=15, min_child_samples=25, subsample=0.8, subsample_freq=1,
           colsample_bytree=0.8, reg_lambda=3.0, verbose=-1, n_jobs=2)


def gbm(tr, te, feats, target):
    """rata-rata 5 benih agar stabil"""
    ps = []
    for s in range(5):
        m = lgb.LGBMRegressor(random_state=SEED + s, **PAR).fit(tr[feats], tr[target])
        ps.append(m.predict(te[feats]))
    return np.mean(ps, 0)


def metode(t, data=P, latih_dari=2021):
    """Semua metode untuk tahun uji t (latih hanya < t). Kembalikan dict nama → prediksi."""
    tr = data[(data.tahun < t) & (data.tahun >= latih_dari) & data.d.notna()].copy()
    te = data[data.tahun == t].copy()
    tr["e_rasio"] = tr.p0 - tr.est_rasio
    out = {
        "H0 · Persistensi (P0 tahun lalu)": te.p0_l1.values,
        "H0 · Penyelarasan provinsi (rasio)": te.est_rasio.values,
        "H0 · Rasio + koreksi LightGBM": te.est_rasio.values + gbm(tr, te, F_H0, "e_rasio"),
    }
    if SAT:
        out["H0 · Rasio + koreksi LightGBM + satelit"] = te.est_rasio.values + gbm(tr, te, F_H0 + SAT_F, "e_rasio")
    # horizon H1: tanpa informasi provinsi tahun t
    out["H1 · Persistensi"] = te.p0_l1.values
    trend = te.p0_l1 * np.clip(te.p0_l1 / te.p0_l2, 0.85, 1.15) ** 0.5     # tren teredam
    out["H1 · Tren teredam"] = trend.values
    out["H1 · LightGBM (lag)"] = te.p0_l1.values + gbm(tr, te, F_H1, "d")
    if SAT:
        out["H1 · LightGBM (lag + satelit)"] = te.p0_l1.values + gbm(tr, te, F_H1 + [c + "_l1" for c in SAT_F], "d")
    return te, out


# ------------------------------------------------------------------ uji out-of-time 2025 & 2026
hasil, PRED = [], {}
for t in (2025, 2026):
    te, out = metode(t)
    PRED[t] = (te, out)
    for nm, p in out.items():
        hasil.append(dict(tahun=t, metode=nm, **metrik(te.p0.values, p)))
H = pd.DataFrame(hasil)
print(H.pivot_table(index="metode", columns="tahun", values="mae").round(3))
rata = H.groupby("metode").mae.mean()
TERBAIK_H0 = rata[rata.index.str.startswith("H0")].idxmin()
TERBAIK_H1 = rata[rata.index.str.startswith("H1")].idxmin()
print("terbaik", TERBAIK_H0, TERBAIK_H1)

# ------------------------------------------------------------------ interval konformal Mondrian (per pulau) dari backtest bergulir
CACHE = {}


def backtest(s):
    if s not in CACHE:
        CACHE[s] = metode(s)
    return CACHE[s]


def q_mondrian(t_uji, nama):
    """kuantil 90% |galat| per pulau dari uji bergulir 2022..t_uji−1 (latih < s, uji s)"""
    rs = [pd.DataFrame({"pulau": backtest(s)[0].pulau.values, "r": np.abs(backtest(s)[0].p0.values - backtest(s)[1][nama])})
          for s in range(2022, t_uji)]
    r = pd.concat(rs)
    return {g: float(np.quantile(d.r, min(1, 0.9 * (len(d) + 1) / len(d)))) for g, d in r.groupby("pulau")}


cak, QM = [], {}
for nama in (TERBAIK_H0, TERBAIK_H1):
    for t in (2025, 2026):
        qd = q_mondrian(t, nama)
        QM[(nama, t)] = qd
        te, out = PRED[t]
        q = te.pulau.map(qd).values
        p = out[nama]
        ok = (te.p0.values >= p - q) & (te.p0.values <= p + q)
        cak.append(dict(metode=nama, tahun=t, q90_rata=float(q.mean()), cakupan=float(ok.mean()), q_pulau=qd,
                        cakupan_pulau=pd.Series(ok).groupby(te.pulau.values).mean().to_dict(),
                        mae_pulau=pd.Series(np.abs(te.p0.values - p)).groupby(te.pulau.values).mean().to_dict()))
print(pd.DataFrame(cak)[["metode", "tahun", "q90_rata", "cakupan"]])

# ------------------------------------------------------------------ tabel prediksi per kab untuk dashboard
rows = []
for t in (2025, 2026):
    te, out = PRED[t]
    d = pd.DataFrame({"kode_bps": te.kode_bps.values, "tahun": t, "pulau": te.pulau.values, "p0_aktual": te.p0.values,
                      "p0_lalu": te.p0_l1.values, "nowcast": out[TERBAIK_H0], "nowcast_q90": te.pulau.map(QM[(TERBAIK_H0, t)]).values,
                      "forecast": out[TERBAIK_H1], "forecast_q90": te.pulau.map(QM[(TERBAIK_H1, t)]).values,
                      "rasio_prov": out["H0 · Penyelarasan provinsi (rasio)"]})
    rows.append(d)
NC = pd.concat(rows)
NC["galat_nowcast"] = NC.nowcast - NC.p0_aktual
NC["galat_forecast"] = NC.forecast - NC.p0_aktual
NC["arah_benar"] = np.sign(NC.nowcast - NC.p0_lalu) == np.sign(NC.p0_aktual - NC.p0_lalu)
NC.to_parquet(OUT / "nowcast.parquet", index=False)

# ------------------------------------------------------------------ proyeksi indikatif Maret 2027 (H1, dilatih s.d. 2026)
nxt = P[P.tahun == 2026].copy()
nxt["tahun"] = 2027
nxt["p0_l2"], nxt["p0_l1"] = nxt.p0_l1, nxt.p0
nxt["d_l2"], nxt["d_l1"] = nxt.d_l1, nxt.d
nxt["pv_l1"] = nxt.p0prov
if SAT:
    for c in SAT_F:
        nxt[c + "_l1"] = nxt[c]
nxt["p0"], nxt["d"] = np.nan, np.nan
P2 = pd.concat([P, nxt], ignore_index=True)
tr = P2[(P2.tahun <= 2026) & (P2.tahun >= 2021) & P2.d.notna()]
if TERBAIK_H1 == "H1 · Tren teredam":
    proy = (nxt.p0_l1 * np.clip(nxt.p0_l1 / nxt.p0_l2, 0.85, 1.15) ** 0.5).values
elif TERBAIK_H1 == "H1 · Persistensi":
    proy = nxt.p0_l1.values
else:
    feats = F_H1 + ([c + "_l1" for c in SAT_F] if "satelit" in TERBAIK_H1 else [])
    proy = nxt.p0_l1.values + gbm(tr, nxt, feats, "d")
q27 = q_mondrian(2027, TERBAIK_H1)      # kalibrasi dari seluruh uji bergulir 2022–2026
q = nxt.pulau.map(q27).values
PR = pd.DataFrame({"kode_bps": nxt.kode_bps.values, "p0_2026": nxt.p0_l1.values, "proyeksi_2027": proy,
                   "lo90": np.clip(proy - q, 0, None), "hi90": proy + q})
PR["delta"] = PR.proyeksi_2027 - PR.p0_2026
PR.to_parquet(OUT / "proyeksi2027.parquet", index=False)
print(PR.describe().round(2))

# P0 nasional tertimbang penduduk (cek konsistensi agregat vs angka resmi nasional)
pop = K.set_index("kode_bps").penduduk_2024
agg = {int(t): float((NC[NC.tahun == t].set_index("kode_bps").nowcast * pop).sum() / pop.sum()) for t in (2025, 2026)}
akt = {int(t): float((NC[NC.tahun == t].set_index("kode_bps").p0_aktual * pop).sum() / pop.sum()) for t in (2025, 2026)}

simpan_json(dict(satelit=SAT, uji=H.to_dict("records"), terbaik_h0=TERBAIK_H0, terbaik_h1=TERBAIK_H1, konformal=cak,
                 agregat_nowcast=agg, agregat_aktual=akt, q27=q27,
                 arah_benar={int(t): float(NC[NC.tahun == t].arah_benar.mean()) for t in (2025, 2026)}),
            "model_nowcast.json")

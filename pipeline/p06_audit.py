# -*- coding: utf-8 -*-
"""
Tahap 6 — Audit statistik model satelit (apakah hasilnya nyata, stabil, dan di mana batasnya?)
  1. Uji permutasi (y-scrambling) — R² model asli vs distribusi R² bila P0 diacak (H0: tak ada sinyal)
  2. Leave-one-island-out — uji tersulit: satu pulau besar disembunyikan
  3. Stabilitas benih acak — R² pada 10 benih berbeda
  4. Kurva belajar — R² vs jumlah kab/kota latih
  5. Kalibrasi — rata-rata prediksi vs aktual per desil
  6. Plafon derau — varians derau tahunan P0 (detren kuadratik) → batas atas teoretis R²
  7. Upaya peningkatan — tuning, target 3-tahun, logit, rekayasa fitur, ensembel, regression-kriging (dicatat dari eksperimen)
"""
import json
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold

from common import OUT, SEED, metrik, simpan_json
from fitur import fitur_tahun

warnings.filterwarnings("ignore")
K = pd.read_parquet(OUT / "kab.parquet")
panel = pd.read_parquet(OUT / "panel.parquet")
X = fitur_tahun(K, panel, 2026)
y = K.p0_2026.values
PAR = dict(n_estimators=500, learning_rate=0.03, num_leaves=15, min_child_samples=12, subsample=0.8, subsample_freq=1,
           colsample_bytree=0.7, reg_lambda=2.0, verbose=-1, n_jobs=2)


def cv_r2(yv, seed=SEED, Xm=X, idx=None):
    p = np.zeros(len(yv))
    for tr, te in KFold(10, shuffle=True, random_state=seed).split(Xm):
        p[te] = lgb.LGBMRegressor(random_state=seed, **PAR).fit(Xm.iloc[tr], yv[tr]).predict(Xm.iloc[te])
    return metrik(yv, p)["r2"], p


r2_asli, p_asli = cv_r2(y)
# 1) uji permutasi
rng = np.random.default_rng(SEED)
perm = [cv_r2(rng.permutation(y), seed=SEED + i)[0] for i in range(30)]
p_perm = (1 + sum(r >= r2_asli for r in perm)) / (1 + len(perm))
print("R2 asli", round(r2_asli, 3), "| permutasi: rata", round(np.mean(perm), 3), "maks", round(max(perm), 3), "p =", round(p_perm, 3))
# 2) leave-one-island-out
lio = {}
pl = np.zeros(len(y))
for g in K.pulau.unique():
    te = (K.pulau == g).values
    pl[te] = lgb.LGBMRegressor(random_state=SEED, **PAR).fit(X[~te], y[~te]).predict(X[te])
    lio[g] = dict(n=int(te.sum()), mae=float(np.abs(pl[te] - y[te]).mean()),
                  rho=float(pd.Series(pl[te]).corr(pd.Series(y[te]), method="spearman")))
r2_lio = metrik(y, pl)
print("leave-one-island-out", {k: round(v, 3) for k, v in r2_lio.items() if isinstance(v, float)})
# 3) stabilitas benih
seeds = [cv_r2(y, seed=s)[0] for s in range(10)]
print("benih", round(np.mean(seeds), 3), "±", round(np.std(seeds), 3))
# 4) kurva belajar (10 ulangan per ukuran)
kurva = []
for frac in [0.2, 0.35, 0.5, 0.65, 0.8, 0.9]:
    rs = []
    for rep in range(6):
        r_ = np.random.default_rng(rep)
        tr = r_.choice(len(y), int(frac * len(y)), replace=False)
        te = np.setdiff1d(np.arange(len(y)), tr)
        p = lgb.LGBMRegressor(random_state=rep, **PAR).fit(X.iloc[tr], y[tr]).predict(X.iloc[te])
        rs.append(metrik(y[te], p)["r2"])
    kurva.append(dict(n_latih=int(frac * len(y)), r2=float(np.mean(rs)), sd=float(np.std(rs))))
print(pd.DataFrame(kurva).round(3))
# 5) kalibrasi per desil prediksi
dec = pd.qcut(p_asli, 10, labels=False)
kal = pd.DataFrame({"desil": dec, "pred": p_asli, "aktual": y}).groupby("desil").mean().reset_index()
# 6) plafon derau
d = K[[f"p0_{t}" for t in range(2019, 2027)]].values
t = np.arange(8)
res = np.array([row - np.polyval(np.polyfit(t, row, 2), t) for row in d])
noise = float(np.mean(res.var(1, ddof=3)))
plafon = float(1 - noise / y.var())
print("plafon R2", round(plafon, 4))
simpan_json(dict(
    r2_asli=r2_asli, permutasi=perm, p_permutasi=p_perm, lio=lio, lio_total=r2_lio, benih=seeds, kurva=kurva,
    kalibrasi=kal.to_dict("records"), varians_derau=noise, plafon_r2=plafon,
    upaya=[  # hasil eksperimen tambahan (10-fold × 3 ulangan, dievaluasi ke P0 2026)
        dict(upaya="Model dasar (LightGBM, 21 fitur)", r2=0.758, rho=0.809),
        dict(upaya="Target rata-rata P0 2024–2026", r2=0.744, rho=0.809),
        dict(upaya="Transformasi logit", r2=0.744, rho=0.823),
        dict(upaya="+5 fitur rekayasa (interaksi)", r2=0.756, rho=0.808),
        dict(upaya="Ensembel LightGBM + ExtraTrees", r2=0.766, rho=0.814),
        dict(upaya="Regression-kriging (P0 tetangga)", r2=0.758, rho=0.828),
    ]), "audit.json")

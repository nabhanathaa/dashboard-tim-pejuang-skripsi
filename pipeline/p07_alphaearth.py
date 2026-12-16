# -*- coding: utf-8 -*-
"""
Tahap 7 — Eksperimen foundation model: Google DeepMind AlphaEarth Foundations (Satellite Embedding V1, 2024).

Pertanyaan : apakah representasi 64 dimensi hasil pembelajaran mandiri atas citra multi-sensor (Sentinel-1/2, Landsat, iklim, dll.)
             menambah daya jelas di atas 21 fitur satelit rancangan tim?
Data       : raw/gee/satria_ae_rata_2024.csv (rata-rata luas, skala 300 m) & satria_ae_penduduk_2024.csv (tertimbang penduduk GPW, 1 km)
Uji        : skenario B (10-fold × 3) dan A (leave-one-province-out), tanpa kebocoran — skor embedding dihitung out-of-fold
             DI DALAM data latih (stacking bersarang).
Keluaran   : kunci "alphaearth" di data/model_satelit.json (dipakai tab Lab Model → Audit).
"""
import json
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import KFold, LeaveOneGroupOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import OUT, RAW, SEED, metrik
from fitur import fitur_tahun

warnings.filterwarnings("ignore")
K = pd.read_parquet(OUT / "kab.parquet")
panel = pd.read_parquet(OUT / "panel.parquet")
X = fitur_tahun(K, panel, 2026)
y = K.p0_2026.values
kode = K.kode_bps.astype(str).values
rd = lambda f: pd.read_csv(RAW / "gee" / f, dtype={"kode_bps": str}).set_index("kode_bps").loc[kode].reset_index(drop=True)
A, P = rd("satria_ae_rata_2024.csv"), rd("satria_ae_penduduk_2024.csv")
E = pd.concat([A, P], axis=1)
assert not E.isna().any().any() and len(E) == 514

LGB_PAR = dict(n_estimators=700, learning_rate=0.02, num_leaves=15, min_child_samples=12, subsample=0.8,
               subsample_freq=1, colsample_bytree=0.7, reg_lambda=2.0, verbose=-1, n_jobs=2)
LG = lambda: lgb.LGBMRegressor(random_state=SEED, **LGB_PAR)
ET = lambda: ExtraTreesRegressor(600, min_samples_leaf=2, max_features=0.5, n_jobs=2, random_state=SEED)
RG = lambda: make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 4, 40)))
SB = [list(KFold(10, shuffle=True, random_state=SEED + r).split(X)) for r in range(3)]
SA = list(LeaveOneGroupOut().split(X, y, K.kode_prov.values))


def biasa(make, Xm, splits):
    p = np.zeros(len(y))
    for tr, te in splits:
        p[te] = make().fit(Xm.iloc[tr], y[tr]).predict(Xm.iloc[te])
    return np.clip(p, .3, None)


def tumpuk(make, splits):
    """21 fitur + skor_ae (Ridge-log atas 128 dimensi embedding, out-of-fold di dalam data latih)."""
    p = np.zeros(len(y))
    for tr, te in splits:
        rg = RG()
        s_tr = cross_val_predict(rg, E.iloc[tr], np.log(y[tr]), cv=KFold(5, shuffle=True, random_state=SEED))
        s_te = rg.fit(E.iloc[tr], np.log(y[tr])).predict(E.iloc[te])
        m = make().fit(X.iloc[tr].assign(skor_ae=s_tr), y[tr])
        p[te] = m.predict(X.iloc[te].assign(skor_ae=s_te))
    return np.clip(p, .3, None)


rata = lambda f: np.mean([f(s) for s in SB], 0)
hasil = {}
hasil["B_dasar"] = metrik(y, rata(lambda s: biasa(LG, X, s)))
hasil["B_ae_saja"] = metrik(y, rata(lambda s: biasa(LG, P, s)))
pb_l, pb_e = rata(lambda s: tumpuk(LG, s)), rata(lambda s: tumpuk(ET, s))
hasil["B_gabung"] = metrik(y, (pb_l + pb_e) / 2)
hasil["A_dasar"] = metrik(y, biasa(LG, X, SA))
hasil["A_gabung"] = metrik(y, (tumpuk(LG, SA) + tumpuk(ET, SA)) / 2)
for k, v in hasil.items():
    print(f"{k:10s} R² {v['r2']:.3f} ρ {v['rho']:.3f} MAE {v['mae']:.2f}")

MA = json.loads((OUT / "model_satelit.json").read_text(encoding="utf-8"))
MA["alphaearth"] = dict(
    n_dim=64, tahun=2024, sumber="GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL (Google DeepMind AlphaEarth Foundations)",
    r2=hasil["B_gabung"]["r2"], rho=hasil["B_gabung"]["rho"],
    r2_saja=hasil["B_ae_saja"]["r2"], rho_saja=hasil["B_ae_saja"]["rho"],
    r2_dasar=hasil["B_dasar"]["r2"], r2_A_dasar=hasil["A_dasar"]["r2"], r2_A_gabung=hasil["A_gabung"]["r2"],
    rho_A_dasar=hasil["A_dasar"]["rho"], rho_A_gabung=hasil["A_gabung"]["rho"],
    keputusan="Tidak dipakai di model utama: naik +0,01 di skenario B tetapi turun di skenario A (provinsi tanpa data).")
(OUT / "model_satelit.json").write_text(json.dumps(MA, ensure_ascii=False, indent=1), encoding="utf-8")
print("tersimpan → model_satelit.json[alphaearth]")

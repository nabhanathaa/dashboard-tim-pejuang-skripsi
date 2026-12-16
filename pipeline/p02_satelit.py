# -*- coding: utf-8 -*-
"""
Tahap 2 — Track A: "Membaca kemiskinan dari luar angkasa".

Pertanyaan : seberapa akurat sinyal satelit & geospasial (TANPA data kesejahteraan hasil survei) memetakan P0 kab/kota 2026?
Validasi tiga skenario (semua out-of-sample):
  A · Leave-One-Province-Out (38 lipatan)  → provinsi yang sama sekali tanpa data (uji terberat)
  B · K-Fold acak 10 lipatan × 3 ulangan   → sebagian kab/kota tanpa data (mengisi celah)
  C · Downscaling: satelit + P0 provinsi, LOPO → membagi angka provinsi ke kab/kota
Keluaran   : prediksi out-of-fold (skenario B = "perkiraan satelit"), interval konformal 90%, SHAP, tipologi
             "wajah kemiskinan" (klaster SHAP), kemiskinan tersembunyi (residual), Moran's I & LISA, uji stabilitas waktu.
"""
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
import shap
from esda.moran import Moran, Moran_Local
from libpysal.weights import KNN
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import RidgeCV
from sklearn.metrics import silhouette_score
from sklearn.model_selection import KFold, LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import OUT, SEED, metrik, simpan_json
from fitur import LABEL, ada_gee, fitur_tahun

warnings.filterwarnings("ignore")
K = pd.read_parquet(OUT / "kab.parquet")
panel = pd.read_parquet(OUT / "panel.parquet")
GEE_OK = ada_gee(K)
TAHUN_A = 2026
X = fitur_tahun(K, panel, TAHUN_A)
y = K[f"p0_{TAHUN_A}"].values
grp = K.kode_prov.values
FEAT = list(X.columns)
print("GEE:", GEE_OK, "| fitur:", len(FEAT), FEAT)

LGB_PAR = dict(n_estimators=700, learning_rate=0.02, num_leaves=15, min_child_samples=12, subsample=0.8,
               subsample_freq=1, colsample_bytree=0.7, reg_lambda=2.0, verbose=-1, n_jobs=2)
MODEL = {
    "Regresi Ridge (log)": lambda: make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 30))),
    "Random Forest": lambda: RandomForestRegressor(500, min_samples_leaf=3, max_features=0.5, n_jobs=2, random_state=SEED),
    "LightGBM": lambda: lgb.LGBMRegressor(random_state=SEED, **LGB_PAR),
}
LOGT = {"Regresi Ridge (log)": True}
SPLIT_A = list(LeaveOneGroupOut().split(X, y, grp))
SPLIT_B = [list(KFold(10, shuffle=True, random_state=SEED + r).split(X)) for r in range(3)]


def oof(nama, Xm, splits):
    p = np.zeros(len(y))
    for tr, te in splits:
        m = MODEL[nama]()
        lg = LOGT.get(nama, False)
        m.fit(Xm.iloc[tr], np.log(y[tr]) if lg else y[tr])
        q = m.predict(Xm.iloc[te])
        p[te] = np.exp(q) if lg else q
    return np.clip(p, 0.3, None)


def oof_rep(nama, Xm):
    return np.mean([oof(nama, Xm, s) for s in SPLIT_B], 0)


# ------------------------------------------------------------------ 1) perbandingan model × skenario
hasil, PRED_A, PRED_B = [], {}, {}
for sk, split in (("A", SPLIT_A), ("B", SPLIT_B[0])):
    base = np.zeros(len(y))
    for tr, te in split:
        base[te] = y[tr].mean()
    hasil.append(dict(skenario=sk, model="Baseline (rata-rata)", **metrik(y, base)))
for nm in MODEL:
    PRED_A[nm] = oof(nm, X, SPLIT_A)
    PRED_B[nm] = oof_rep(nm, X)
    hasil.append(dict(skenario="A", model=nm, **metrik(y, PRED_A[nm])))
    hasil.append(dict(skenario="B", model=nm, **metrik(y, PRED_B[nm])))
    print(nm, "A", round(hasil[-2]["r2"], 3), "B", round(hasil[-1]["r2"], 3))
ENS = "Ensembel RF + LightGBM"
PRED_A[ENS] = (PRED_A["Random Forest"] + PRED_A["LightGBM"]) / 2
PRED_B[ENS] = (PRED_B["Random Forest"] + PRED_B["LightGBM"]) / 2
hasil.append(dict(skenario="A", model=ENS, **metrik(y, PRED_A[ENS])))
hasil.append(dict(skenario="B", model=ENS, **metrik(y, PRED_B[ENS])))
# skenario C: downscaling (satelit + P0 provinsi)
XC = X.assign(p0prov=K[f"p0prov_{TAHUN_A}"].values)
pc = (oof("Random Forest", XC, SPLIT_A) + oof("LightGBM", XC, SPLIT_A)) / 2
hasil.append(dict(skenario="C", model=ENS, **metrik(y, pc)))
H = pd.DataFrame(hasil)
print(H[["skenario", "model", "mae", "r2", "rho"]].round(3).to_string())
TERBAIK = H[H.skenario == "B"].sort_values("mae").model.iloc[0]
p_oof = PRED_B[TERBAIK]

# top-20% (kuintil termiskin) — ketepatan penargetan
def hit_q(y, p, q=0.2):
    k = int(round(len(y) * q))
    return len(set(np.argsort(-y)[:k]) & set(np.argsort(-p)[:k])) / k


tgt = {sk: hit_q(y, pr[TERBAIK]) for sk, pr in (("A", PRED_A), ("B", PRED_B))}
tgt["C"] = hit_q(y, pc)
print("ketepatan kuintil termiskin", tgt)

# peran koordinat: model tanpa lintang/bujur (skenario B, 3 ulangan)
X_nc = X.drop(columns=[c for c in ["lat", "lon"] if c in X])
r2_nokoord = metrik(y, np.mean([oof("LightGBM", X_nc, s) for s in SPLIT_B], 0))["r2"]
print("R2 tanpa koordinat", round(r2_nokoord, 3))

# ablasi kelompok fitur (skenario B, ensembel 1 ulangan)
kel = {}
for c in FEAT:
    kel.setdefault(LABEL[c][1], []).append(c)
r2_full = metrik(y, PRED_B[TERBAIK])["r2"]
abl = []
for g, cols in kel.items():
    if g == "Lokasi":
        continue
    Xm = X.drop(columns=cols)
    pm = (oof("Random Forest", Xm, SPLIT_B[0]) + oof("LightGBM", Xm, SPLIT_B[0])) / 2
    abl.append(dict(kelompok=g, n_fitur=len(cols), r2_tanpa=metrik(y, pm)["r2"], turun_r2=r2_full - metrik(y, pm)["r2"]))
abl = sorted(abl, key=lambda d: -d["turun_r2"])
print(pd.DataFrame(abl).round(3))

# ------------------------------------------------------------------ 2) interval konformal 90% (residual out-of-fold, skala log → multiplikatif)
r = np.abs(np.log(y) - np.log(p_oof))
n = len(r)
q90 = float(np.quantile(r, min(1, 0.9 * (n + 1) / n)))
lo, hi = p_oof * np.exp(-q90), p_oof * np.exp(q90)
cov = (y >= lo) & (y <= hi)
cov_pulau = pd.Series(cov).groupby(K.pulau.values).mean().round(3).to_dict()
print("q90", round(q90, 3), "cakupan", round(cov.mean(), 3), cov_pulau)

# ------------------------------------------------------------------ 3) stabilitas waktu: latih 2024 → uji 2026 (fitur 2026)
X24 = fitur_tahun(K, panel, 2024)
# lebih jujur: OOF skenario B dengan model dilatih 2024 dan dievaluasi pada P0 2026
p_tb = np.zeros(len(y))
for tr, te in SPLIT_B[0]:
    a = MODEL["Random Forest"]().fit(X24.iloc[tr], K.p0_2024.values[tr]).predict(X.iloc[te])
    b = MODEL["LightGBM"]().fit(X24.iloc[tr], K.p0_2024.values[tr]).predict(X.iloc[te])
    p_tb[te] = (a + b) / 2
stab = dict(latih="2024", uji="2026", **metrik(y, p_tb))
print("stabilitas waktu", {k: round(v, 3) for k, v in stab.items() if isinstance(v, float)})

# ------------------------------------------------------------------ 4) model final + SHAP (LightGBM, P0 dalam poin persen)
final = lgb.LGBMRegressor(random_state=SEED, **LGB_PAR).fit(X, y)
expl = shap.TreeExplainer(final)
S = expl.shap_values(X)
base_val = float(np.atleast_1d(expl.expected_value)[0])
imp = pd.DataFrame({"fitur": FEAT, "mean_abs_shap": np.abs(S).mean(0)}).sort_values("mean_abs_shap", ascending=False)
imp["label"] = imp.fitur.map(lambda c: LABEL[c][0])
imp["kelompok"] = imp.fitur.map(lambda c: LABEL[c][1])
# arah hubungan: korelasi Spearman nilai fitur vs SHAP
imp["arah"] = [float(pd.Series(X[c].values).corr(pd.Series(S[:, FEAT.index(c)]), method="spearman")) if X[c].std() > 0 else 0.0
               for c in imp.fitur]
print(imp[["label", "mean_abs_shap", "arah"]].round(3).to_string())

# ------------------------------------------------------------------ 5) tipologi = klaster pada vektor SHAP (tanpa lat/lon)
drop_loc = [c for c in ["lat", "lon"] if c in FEAT]
SD = pd.DataFrame(S, columns=FEAT).drop(columns=drop_loc)
sils = {}
for k in range(2, 7):
    km_ = KMeans(k, n_init=50, random_state=SEED).fit(SD)
    sils[k] = float(silhouette_score(SD, km_.labels_))
print("silhouette", {k: round(v, 3) for k, v in sils.items()})
K_TIP = 3                      # 3 kelas: dapat dibedakan pembaca buta warna di peta (validator CVD semua-pasangan)
km = KMeans(K_TIP, n_init=100, random_state=SEED).fit(SD)
ordr = pd.Series(y).groupby(km.labels_).mean().sort_values(ascending=False).index.tolist()
lab = np.array([{o: i for i, o in enumerate(ordr)}[l] for l in km.labels_])
prof_shap = SD.groupby(lab).mean()
prof_x = X.drop(columns=drop_loc).groupby(lab).median()
print(pd.DataFrame({"n": pd.Series(lab).value_counts().sort_index(), "p0": pd.Series(y).groupby(lab).mean()}))
print(prof_shap.round(2).T)
print(prof_x.round(2).T)

# ------------------------------------------------------------------ 6) kemiskinan tersembunyi & autokorelasi spasial
resid = y - p_oof                                   # + = lebih miskin daripada wilayah lain yang secara fisik serupa
z = (resid - resid.mean()) / resid.std()
status = np.where(z > 1.5, "Lebih miskin dari citra satelit",
                  np.where(z < -1.5, "Lebih sejahtera dari citra satelit", "Sesuai citra satelit"))
W = KNN.from_array(K[["lon", "lat"]].values, k=6)
W.transform = "r"
mi_y = Moran(y, W, permutations=999)
mi_r = Moran(resid, W, permutations=999)
lisa = Moran_Local(y, W, permutations=999, seed=SEED)
sig = lisa.p_sim < 0.05
lisa_lab = np.where(~sig, "Tidak signifikan", np.select(
    [lisa.q == 1, lisa.q == 3, lisa.q == 2, lisa.q == 4],
    ["Kantong miskin (HH)", "Kantong sejahtera (LL)", "Pulau sejahtera di tengah miskin (LH)", "Pulau miskin di tengah sejahtera (HL)"], "?"))
print("Moran y", round(mi_y.I, 3), mi_y.p_sim, "| residual", round(mi_r.I, 3), mi_r.p_sim)

# ------------------------------------------------------------------ simpan
out = K[["kode_bps"]].copy()
out["p0_aktual"] = y
out["p0_satelit"], out["lo90"], out["hi90"] = p_oof, lo, hi
out["pred_lopo"] = PRED_A[TERBAIK]
out["pred_downscale"] = pc
out["pred_dari2024"] = p_tb
out["dalam_interval"] = cov
out["residual"], out["z_residual"], out["status_satelit"] = resid, z, status
out["tipologi_id"] = lab
out["lisa"], out["lisa_p"] = lisa_lab, lisa.p_sim
out.to_parquet(OUT / "satelit_pred.parquet", index=False)
pd.DataFrame(S, columns=FEAT).assign(kode_bps=K.kode_bps.values).to_parquet(OUT / "shap.parquet", index=False)
X.assign(kode_bps=K.kode_bps.values).to_parquet(OUT / "fitur_A.parquet", index=False)

simpan_json(dict(
    gee=GEE_OK, tahun=TAHUN_A, n=int(len(y)), n_fitur=len(FEAT), fitur=FEAT, label={c: LABEL[c] for c in FEAT},
    terbaik=TERBAIK, r2_tanpa_koordinat=r2_nokoord, model=H.to_dict("records"), ketepatan_kuintil=tgt, ablasi=abl, q90_log=q90,
    cakupan=float(cov.mean()), cakupan_pulau=cov_pulau, stabilitas=stab, shap_base=base_val,
    importance=imp.to_dict("records"),
    tipologi=dict(k=K_TIP, silhouette=sils, profil_shap=prof_shap.to_dict("index"), profil_x=prof_x.to_dict("index"),
                  n=pd.Series(lab).value_counts().sort_index().to_dict(), p0=pd.Series(y).groupby(lab).mean().to_dict()),
    moran=dict(I_p0=float(mi_y.I), p_p0=float(mi_y.p_sim), I_res=float(mi_r.I), p_res=float(mi_r.p_sim)),
    lisa_n=pd.Series(lisa_lab).value_counts().to_dict(), n_status=pd.Series(status).value_counts().to_dict(),
), "model_satelit.json")
print("selesai; terbaik:", TERBAIK)

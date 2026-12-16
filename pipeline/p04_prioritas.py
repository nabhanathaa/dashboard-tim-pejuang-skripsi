# -*- coding: utf-8 -*-
"""
Tahap 4 — Indeks Prioritas SATRIA (analisis keputusan multikriteria) + uji ketahanan bobot.
Skor = Σ bobot × peringkat-persentil komponen (0–100; makin tinggi = makin prioritas).
Ketahanan: 5.000 set bobot acak Dirichlet di sekitar bobot dasar → peluang masuk 50 besar.
"""
import numpy as np
import pandas as pd

from common import OUT, SEED, simpan_json

K = pd.read_parquet(OUT / "kab.parquet")
A = pd.read_parquet(OUT / "satelit_pred.parquet")
PR = pd.read_parquet(OUT / "proyeksi2027.parquet")
D = K.merge(A, on="kode_bps").merge(PR[["kode_bps", "proyeksi_2027", "delta"]], on="kode_bps")

D["miskin_jiwa_2026"] = D.p0_2026 / 100 * D.penduduk_2024              # estimasi (penduduk 2024)
D["perubahan_19_26"] = D.p0_2026 - D.p0_2019                           # pp; + = memburuk
D["laju_relatif"] = (D.p0_2026 / D.p0_2019 - 1) * 100                  # % ; makin kecil penurunannya = prioritas

KOMP = {  # kolom: (label, bobot dasar, arah +1 = makin besar makin prioritas)
    "p0_2026":          ("Tingkat kemiskinan 2026", 0.25, +1),
    "miskin_jiwa_2026": ("Jumlah penduduk miskin", 0.20, +1),
    "p1":               ("Kedalaman kemiskinan (P1)", 0.15, +1),
    "laju_relatif":     ("Lambatnya penurunan 2019–2026", 0.15, +1),
    "z_residual":       ("Kemiskinan tersembunyi (tak tampak satelit)", 0.10, +1),
}
if "acc_kota_pw" in D:
    KOMP["acc_kota_pw"] = ("Keterpencilan (waktu tempuh ke kota)", 0.15, +1)
else:  # cadangan: biaya hidup/konstruksi mahal sebagai proksi keterpencilan
    KOMP["ikk"] = ("Kemahalan wilayah (IKK, proksi keterpencilan)", 0.15, +1)

R = pd.DataFrame({c: D[c].rank(pct=True) * 100 * (1 if a > 0 else -1) for c, (_, _, a) in KOMP.items()})
w0 = np.array([v[1] for v in KOMP.values()])
w0 = w0 / w0.sum()
D["skor_prioritas"] = R.values @ w0
D["peringkat"] = D.skor_prioritas.rank(ascending=False, method="first").astype(int)

rng = np.random.default_rng(SEED)
W = rng.dirichlet(w0 * 40, size=5000)                 # konsentrasi 40 → variasi bobot ±~6 poin
S = R.values @ W.T                                     # 514 × 5000
rk = (-S).argsort(0).argsort(0) + 1
D["peluang_top50"] = (rk <= 50).mean(1)
D["rentang_peringkat_lo"] = np.percentile(rk, 5, axis=1).astype(int)
D["rentang_peringkat_hi"] = np.percentile(rk, 95, axis=1).astype(int)
D["kelas_prioritas"] = pd.cut(D.peringkat, [0, 50, 150, 300, 600], labels=["Sangat tinggi", "Tinggi", "Sedang", "Rendah"]).astype(str)

for c in R:
    D["pr_" + c] = R[c].values
D[["kode_bps", "skor_prioritas", "peringkat", "peluang_top50", "rentang_peringkat_lo", "rentang_peringkat_hi",
   "kelas_prioritas", "miskin_jiwa_2026", "perubahan_19_26", "laju_relatif"] + ["pr_" + c for c in R]].to_parquet(
    OUT / "prioritas.parquet", index=False)
simpan_json(dict(komponen={c: dict(label=v[0], bobot=v[1]) for c, v in KOMP.items()},
                 stabil_top50=int(((D.peluang_top50 >= 0.9)).sum()),
                 top10=D.nsmallest(10, "peringkat")[["nama", "provinsi", "p0_2026", "skor_prioritas", "peluang_top50"]].to_dict("records")),
            "prioritas.json")
print(D.nsmallest(15, "peringkat")[["nama", "provinsi", "p0_2026", "miskin_jiwa_2026", "skor_prioritas", "peluang_top50",
                                    "rentang_peringkat_lo", "rentang_peringkat_hi"]].to_string())

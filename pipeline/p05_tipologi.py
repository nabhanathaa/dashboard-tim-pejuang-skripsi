# -*- coding: utf-8 -*-
"""
Tahap 5 — Tipologi "wajah kemiskinan" (dari klaster SHAP, tahap 2) → nama, ciri terukur, dan paket rekomendasi.
Nama diberikan setelah membaca profil SHAP & median fitur tiap klaster (lihat log p02); ciri & angka dihitung ulang di sini.
"""
import json

import numpy as np
import pandas as pd

from common import OUT, simpan_json

K = pd.read_parquet(OUT / "kab.parquet")
A = pd.read_parquet(OUT / "satelit_pred.parquet")
X = pd.read_parquet(OUT / "fitur_A.parquet")
MA = json.loads((OUT / "model_satelit.json").read_text(encoding="utf-8"))
D = K.merge(A, on="kode_bps").merge(X.drop(columns=[c for c in X.columns if c in K.columns and c != "kode_bps"]), on="kode_bps")
D["miskin"] = D.p0_2026 / 100 * D.penduduk_2024
tot = D.miskin.sum()

NAMA = {0: "Pedalaman Gelap & Terisolasi", 1: "Perdesaan Hijau Minim Cahaya", 2: "Wilayah Terang & Terhubung"}
CIRI = {
    0: "Hampir tanpa cahaya malam dan kawasan terbangun, berada di dataran tinggi berlereng curam yang tertutup hutan, "
       "dengan waktu tempuh ke kota berjam-jam. Kemiskinan di sini bersifat struktural dan berakar pada keterisolasian.",
    1: "Vegetasi hijau dan curah hujan tinggi, tetapi cahaya malam dan permukiman masih tipis. Ekonominya bertumpu pada "
       "pertanian/perkebunan subsisten dengan nilai tambah rendah dan rentan terhadap guncangan iklim.",
    2: "Terang, padat, terbangun, dan dekat dengan kota. Persentase miskinnya rendah, tetapi karena penduduknya besar, "
       "di sinilah sebagian besar orang miskin Indonesia tinggal — tersebar di antara warga yang tidak miskin.",
}
REKOM = {
    0: [
        "<b>Konektivitas dulu:</b> jalan penghubung, angkutan perintis, dan internet desa.",
        "<b>Listrik desa</b> (PLN/PLTS off-grid) — kemajuannya terpantau dari cahaya malam.",
        "<b>Layanan menjemput warga:</b> puskesmas keliling, guru & nakes afirmasi, DTSEN door-to-door.",
        "<b>Afirmasi fiskal</b> (Otsus/DAK) dikunci pada target layanan dasar."
    ],
    1: [
        "<b>Produktivitas & nilai tambah:</b> irigasi, benih, pascapanen, hilirisasi via BUMDes.",
        "<b>Akses pasar:</b> jalan usaha tani, sentra logistik, KUR petani/nelayan.",
        "<b>Ketahanan iklim:</b> asuransi tani & bansos adaptif terpicu anomali hujan satelit.",
        "<b>Padat karya</b> di luar musim panen untuk menahan kerentanan musiman."
    ],
    2: [
        "<b>Targetkan rumah tangga, bukan wilayah:</b> verifikasi DTSEN berkala.",
        "<b>Perlindungan sosial adaptif</b> & jaminan sosial pekerja informal kota.",
        "<b>Vokasi & penempatan kerja</b> terhubung industri dan jasa sekitar.",
        "<b>Tekan biaya hidup:</b> hunian terjangkau, transportasi publik, harga pangan."
    ]
}
# ciri terukur: median fitur dibandingkan median nasional
FITUR_CIRI = ["cahaya_lit", "terbangun", "acc_kota", "elev", "slope", "hutan", "lc_tani", "ndvi", "hujan", "no2"]
LABEL = MA["label"]
out = dict(nama={str(k): v for k, v in NAMA.items()}, ciri={str(k): v for k, v in CIRI.items()},
           rekom={str(k): v for k, v in REKOM.items()}, statistik={})
for t, g in D.groupby("tipologi_id"):
    med = {c: float(g[c].median()) for c in FITUR_CIRI if c in g}
    nas = {c: float(D[c].median()) for c in FITUR_CIRI if c in D}
    sh = MA["tipologi"]["profil_shap"][str(t)] if str(t) in MA["tipologi"]["profil_shap"] else MA["tipologi"]["profil_shap"][t]
    top = sorted(((k, v) for k, v in sh.items()), key=lambda kv: -abs(kv[1]))[:4]
    out["statistik"][str(t)] = dict(
        n=int(len(g)), n_kota=int(g.is_kota.sum()), p0_rata=float(g.p0_2026.mean()), p0_median=float(g.p0_2026.median()),
        miskin_juta=float(g.miskin.sum() / 1e6), pangsa_miskin=float(g.miskin.sum() / tot), penduduk_juta=float(g.penduduk_2024.sum() / 1e6),
        pulau=g.pulau.value_counts().to_dict(), contoh=g.nlargest(4, "p0_2026").nama.tolist(),
        median_fitur=med, median_nasional=nas,
        pendorong=[dict(fitur=k, label=LABEL[k][0], shap=float(v)) for k, v in top],
        turun_19_26=float((g.p0_2019 - g.p0_2026).mean()))
    print(t, NAMA[t], len(g), round(g.miskin.sum() / tot * 100, 1), "% orang miskin")
simpan_json(out, "tipologi.json")

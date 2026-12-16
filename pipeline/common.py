# -*- coding: utf-8 -*-
"""Konstanta & utilitas bersama pipeline SATRIA."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
GEE = RAW / "gee"
UAS = RAW / "uas"          # data terolah proyek UAS Visdat (BPS 2024 + VIIRS VNL 2020/2024)
OUT = ROOT / "data"
OUT.mkdir(parents=True, exist_ok=True)

TAHUN = list(range(2019, 2027))
SEED = 2026

# Provinsi hasil pemekaran 2022: sebelum 2024 BPS menyajikan provinsi induk
#   91 Papua Barat · 92 Papua Barat Daya · 94 Papua · 95 Papua Selatan · 96 Papua Tengah · 97 Papua Pegunungan
INDUK = {92: 91, 95: 94, 96: 94, 97: 94}
PROV_PAPUA = {91, 92, 94, 95, 96, 97}   # definisi wilayah provinsi berubah 2023→2024


def simpan_json(obj, nama):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if np.isnan(o) else float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    (OUT / nama).write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=conv), encoding="utf-8")


def metrik(y, p):
    """Ringkasan galat: MAE, RMSE, R², korelasi Spearman, bias."""
    from scipy.stats import spearmanr
    y, p = np.asarray(y, float), np.asarray(p, float)
    ok = ~(np.isnan(y) | np.isnan(p))
    y, p = y[ok], p[ok]
    e = p - y
    ss = ((y - y.mean()) ** 2).sum()
    return dict(n=int(ok.sum()), mae=float(np.abs(e).mean()), rmse=float(np.sqrt((e ** 2).mean())),
                r2=float(1 - (e ** 2).sum() / ss), rho=float(spearmanr(y, p).statistic), bias=float(e.mean()))

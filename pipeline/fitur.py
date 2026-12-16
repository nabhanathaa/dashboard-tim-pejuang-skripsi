# -*- coding: utf-8 -*-
"""Rekayasa fitur penginderaan jauh SATRIA (dipakai Track A dan Track B)."""
import numpy as np
import pandas as pd

# kolom → (label Indonesia, kelompok, satuan)
LABEL = {
    "ln_cahaya_pk":   ("Cahaya malam per kapita (ln)", "Cahaya malam", "ln nW/cm²/sr per 1.000 jiwa"),
    "cahaya_lit":     ("Luas wilayah menyala", "Cahaya malam", "% luas"),
    "ln_cahaya_rata": ("Intensitas cahaya rata-rata (ln)", "Cahaya malam", "ln nW/cm²/sr"),
    "g_cahaya":       ("Pertumbuhan cahaya sejak 2020", "Cahaya malam", "% log-beda"),
    "acc_kota":       ("Waktu tempuh ke kota (ln)", "Akses & layanan", "ln menit, tertimbang penduduk"),
    "elev":           ("Elevasi rata-rata", "Bentang alam", "m dpl"),
    "slope":          ("Kemiringan lereng", "Bentang alam", "derajat"),
    "hutan":          ("Tutupan pohon/hutan", "Bentang alam", "% luas (WorldCover 2021)"),
    "lc_tani":        ("Lahan pertanian", "Bentang alam", "% luas"),
    "lc_basah":       ("Lahan basah/mangrove", "Bentang alam", "% luas"),
    "terbangun":      ("Kawasan terbangun", "Permukiman", "% luas"),
    "g_terbangun":    ("Pertumbuhan kawasan terbangun 2020–25", "Permukiman", "% log-beda"),
    "ln_padat":       ("Kepadatan penduduk (ln)", "Permukiman", "ln jiwa/km²"),
    "ndvi":           ("Kehijauan vegetasi (NDVI)", "Iklim & vegetasi", "indeks"),
    "lst":            ("Suhu permukaan siang", "Iklim & vegetasi", "°C"),
    "hujan":          ("Curah hujan tahunan", "Iklim & vegetasi", "mm/tahun"),
    "no2":            ("NO₂ troposfer (aktivitas industri)", "Iklim & vegetasi", "µmol/m²"),
    "ln_luas":        ("Luas wilayah (ln)", "Lokasi", "ln km²"),
    "is_kota":        ("Status kota", "Lokasi", "1 = kota"),
    "lat":            ("Posisi utara–selatan (lintang)", "Lokasi", "derajat"),
    "lon":            ("Posisi barat–timur (bujur)", "Lokasi", "derajat"),
    "awan":           ("Malam bebas awan", "Lokasi", "malam/tahun"),
}
KELOMPOK_C = {"Cahaya malam": "#f2a600", "Akses & layanan": "#ec4647", "Bentang alam": "#008a17",
              "Permukiman": "#257de0", "Iklim & vegetasi": "#00b894", "Lokasi": "#6a4ce2"}


def ada_gee(K):
    return "acc_kota_pw" in K.columns


def fitur_tahun(K, panel, tahun):
    """Matriks fitur (satelit + geospasial, TANPA data survei) untuk satu tahun referensi."""
    X = pd.DataFrame(index=K.index)
    X["ln_luas"] = np.log(K.luas_km2)
    X["is_kota"] = K.is_kota
    X["lat"], X["lon"] = K.lat, K.lon
    # cahaya malam: produk tahunan VNL (NOAA/EOG 'average_masked' — derau latar & cahaya sesaat sudah dibuang)
    X["ln_cahaya_pk"] = np.log1p(K.cahaya_pk)
    X["cahaya_lit"] = K.pct_menyala
    X["ln_cahaya_rata"] = np.log1p(K.rad_mean_2024)
    X["g_cahaya"] = K.pertumbuhan_cahaya
    X["ln_padat"] = np.log(K.kepadatan)
    if ada_gee(K):
        P = panel[panel.tahun == tahun].set_index("kode_bps").reindex(K.kode_bps)
        X["acc_kota"] = np.log1p(K.acc_kota_pw.values)
        X["elev"], X["slope"] = K.elev.values, K.slope.values
        X["hutan"] = 100 * K.lc_pohon.values
        X["lc_tani"] = 100 * K.lc_pertanian.values
        X["lc_basah"] = 100 * K.lc_lahanbasah.values
        # GHSL: m² terbangun per sel 100 m dibagi luas piksel 1 km → ×10⁴ = % luas terbangun
        X["terbangun"] = 1e4 * (K.built_2025 if tahun >= 2023 else K.built_2020).values
        X["g_terbangun"] = K.built_growth.values
        for c, s_ in [("ndvi", "ndvi"), ("lst", "lst_siang"), ("hujan", "hujan_mm"), ("no2", "no2_umol")]:
            v = P[s_].values.astype(float)
            X[c] = np.where(np.isnan(v), np.nanmedian(v), v)
    else:  # cadangan tanpa GEE
        X["awan"] = K.cfcvg_mean_2024
    return X

# -*- coding: utf-8 -*-
"""Tangkapan layar setiap tab dashboard + kumpulkan error (untuk QA)."""
import sys
import time

from playwright.sync_api import sync_playwright

TABS = ["Ringkasan", "Masalah & Data", "Peta Radar", "Lab Model", "Mengapa Miskin?", "Prioritas & Rekomendasi", "Profil Wilayah", "Metodologi"]
URL = "http://localhost:8599"
pilih = sys.argv[1:] or TABS
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1)
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(URL, wait_until="networkidle")
    time.sleep(6)
    for t in pilih:
        if t != "Ringkasan":
            pg.get_by_role("radio", name=t).first.click() if pg.get_by_role("radio", name=t).count() else pg.get_by_text(t, exact=False).first.click()
            time.sleep(7)
        exc = pg.locator("[data-testid='stException']")
        if exc.count():
            print("EXCEPTION", t, exc.first.inner_text()[:1500])
        nm = t.split()[0].replace("?", "").replace("&", "")
        pg.screenshot(path=f"/tmp/shot_{nm}.png", full_page=False)
        print("ok", t)
    print("console errors:", errs[:8])
    b.close()

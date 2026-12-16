"""Ukur luapan (overflow) tiap tab di beberapa ukuran layar: halaman & kartu."""
import sys, time
from playwright.sync_api import sync_playwright
UK = [(1920, 1080), (1600, 900), (1536, 864), (1366, 768)]
if len(sys.argv) > 1: UK = [tuple(map(int, s.split("x"))) for s in sys.argv[1:]]
import os
TAB = [("Ringkasan", None), ("Masalah & Data", None), ("Peta Radar", None), ("Lab Model", "A · Peta kemiskinan dari satelit"),
       ("Lab Model", "B · Deteksi dini sebelum rilis resmi"), ("Lab Model", "C · Audit & uji ketahanan"), ("Mengapa Miskin?", None),
       ("Prioritas & Rekomendasi", None), ("Simulator Kebijakan", None), ("Profil Wilayah", None), ("Metodologi", None)]
JS = """() => { const se = document.querySelector('[data-testid=stMain]') || document.scrollingElement; const out = {page: se.scrollHeight - se.clientHeight, cards: []};
 document.querySelectorAll('[class*="st-key-c_"],[class*="st-key-t_"],[class*="st-key-tb_"]').forEach(e => {
   const k = [...e.classList].find(c => c.startsWith('st-key-')); const d = e.scrollHeight - e.clientHeight;
   const r = e.getBoundingClientRect();
   if (d > 2 || r.bottom > innerHeight + 1) out.cards.push(k.slice(7) + ':' + d + (r.bottom > innerHeight + 1 ? '(bawah+' + Math.round(r.bottom - innerHeight) + ')' : '')); });
 const ex = document.querySelectorAll('[data-testid=stException]').length; out.exc = ex; return out; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for W, H in UK:
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto("http://localhost:8599", wait_until="networkidle"); time.sleep(5)
        for t, sub in TAB:
            pg.get_by_role("radio", name=t).first.click(); time.sleep(3.2)
            if sub: pg.get_by_text(sub).first.click(); time.sleep(3.2)
            r = pg.evaluate(JS)
            if len(sys.argv) > 1 or r["page"] > 0 or r["cards"] or r["exc"]:
                print(f"{W}x{H} {t[:14]:14s} {(sub or '')[:3]:3s} page+{r['page']:4d} exc{r['exc']} {' '.join(r['cards'])}", flush=True)
            pg.screenshot(path=f"/tmp/u_{W}_{t[:6].replace(' ','')}{(sub or '')[:1]}.png")
        pg.close()
    b.close()

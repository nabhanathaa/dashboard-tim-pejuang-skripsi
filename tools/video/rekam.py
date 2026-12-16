# -*- coding: utf-8 -*-
"""
Perekam video demo SATRIA (tanpa suara) — koreografi otomatis dengan kursor terlihat & efek klik.
Keluaran: /tmp/rec/{intro,app,outro}/f_*.jpg + adegan.json (waktu mulai tiap adegan, untuk naskah & SRT)
Rekaman: Chrome via CDP screencast (JPEG q92), viewport 1600×900 @1,2× = 1920×1080.
"""
import base64
import json
import shutil
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://localhost:8599"
KARTU = Path(__file__).with_name("kartu.html").resolve().as_uri()
OUT = Path("/tmp/rec")
W, H, DPR = 1600, 900, 1.2

KURSOR = r"""
(() => {
  const pasang = () => {
    if (window.__cur) return;
    const c = document.createElement('div');
    c.innerHTML = '<svg width="30" height="30" viewBox="0 0 28 28"><path d="M3 2 L3 22 L8.5 17 L12 25 L15.5 23.5 L12 15.8 L19.5 15.8 Z" fill="#ffffff" stroke="#07142f" stroke-width="1.7" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, {position:'fixed', left:'-50px', top:'-50px', zIndex:2147483647, pointerEvents:'none',
      transform:'translate(-3px,-2px)', filter:'drop-shadow(0 2px 4px rgba(0,0,0,.4))'});
    document.documentElement.appendChild(c); window.__cur = c;
    document.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    document.addEventListener('mousedown', e => {
      const r = document.createElement('div');
      Object.assign(r.style, {position:'fixed', left:(e.clientX-20)+'px', top:(e.clientY-20)+'px', width:'40px', height:'40px',
        borderRadius:'50%', border:'3px solid #f5b83d', background:'rgba(245,184,61,.18)', zIndex:2147483646, pointerEvents:'none',
        transition:'transform .55s ease-out, opacity .55s ease-out'});
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => { r.style.transform = 'scale(1.9)'; r.style.opacity = '0'; });
      setTimeout(() => r.remove(), 700);
    }, true);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pasang); else pasang();
})();
"""


class Perekam:
    def __init__(self, page, nama):
        self.page, self.dir = page, OUT / nama
        shutil.rmtree(self.dir, ignore_errors=True)
        self.dir.mkdir(parents=True)
        self.n, self.meta = 0, []
        self.cdp = page.context.new_cdp_session(page)
        self.cdp.on("Page.screencastFrame", self._frame)

    def _frame(self, p):
        f = self.dir / f"f_{self.n:06d}.jpg"
        f.write_bytes(base64.b64decode(p["data"]))
        self.meta.append((p["metadata"]["timestamp"], f.name))
        self.n += 1
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": p["sessionId"]})
        except Exception:
            pass

    def mulai(self):
        self.t0 = time.time()
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": int(W * DPR),
                                               "maxHeight": int(H * DPR), "everyNthFrame": 1})

    def selesai(self):
        self.cdp.send("Page.stopScreencast")
        self.page.wait_for_timeout(300)
        (self.dir / "frames.json").write_text(json.dumps(self.meta))
        return self.meta


class Aktor:
    """Gerak kursor halus (ease-in-out) + klik + tunggu Streamlit."""

    def __init__(self, page):
        self.p, self.x, self.y = page, W / 2, H / 2

    def jeda(self, ms):
        self.p.wait_for_timeout(ms)

    def gerak(self, x, y, dur=0.7):
        n = max(8, int(dur * 50))
        x0, y0 = self.x, self.y
        for i in range(1, n + 1):
            t = i / n
            e = t * t * (3 - 2 * t)
            self.p.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e)
            self.p.wait_for_timeout(int(dur * 1000 / n))
        self.x, self.y = x, y

    def ke(self, loc, dur=0.7, dx=0.5, dy=0.5):
        loc.wait_for(state="attached", timeout=8000)
        b = loc.bounding_box()
        self.gerak(b["x"] + b["width"] * dx, b["y"] + b["height"] * dy, dur)
        return b

    def klik(self, loc, dur=0.7, tunggu=2200):
        self.ke(loc, dur)
        self.p.mouse.down()
        self.jeda(90)
        self.p.mouse.up()
        self.jeda(tunggu)

    def seret(self, loc, dx_px, dur=1.6, tunggu=2500):
        b = self.ke(loc, 0.6)
        self.p.mouse.down()
        self.jeda(120)
        x0 = b["x"] + b["width"] / 2
        self.gerak(x0 + dx_px, self.y, dur)
        self.jeda(120)
        self.p.mouse.up()
        self.jeda(tunggu)

    def jelajah(self, titik, dur=0.55, diam=650, tempo=0.85):
        """lintasan hover: daftar (x, y) viewport ATAU (key_kartu, fx, fy) relatif terhadap kartu"""
        for t in titik:
            if isinstance(t[0], str):
                b = self.p.locator(f".st-key-{t[0]}").first.bounding_box()
                x, y = b["x"] + b["width"] * t[1], b["y"] + b["height"] * t[2]
            else:
                x, y = t
            self.gerak(x, y, dur)
            self.jeda(int(diam * tempo))


def kartu(page, jenis, detik):
    page.goto(KARTU + ("?k=akhir" if jenis == "akhir" else ""), wait_until="load")
    page.wait_for_timeout(200)
    r = Perekam(page, "outro" if jenis == "akhir" else "intro")
    r.mulai()
    page.wait_for_timeout(int(detik * 1000))
    r.selesai()


def tab(page, nama):
    return page.get_by_role("radio", name=nama).first


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/usr/bin/google-chrome",
                                args=["--no-sandbox", "--force-color-profile=srgb", "--hide-scrollbars"])
        ctx = br.new_context(viewport={"width": W, "height": H}, device_scale_factor=DPR)
        ctx.add_init_script(KURSOR)
        page = ctx.new_page()
        # --- pemanasan cache Streamlit (semua tab sekali) agar rekaman tidak menunggu
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(6000)
        for t in ["Masalah & Data", "Peta Radar", "Lab Model", "Mengapa Miskin?", "Prioritas & Rekomendasi", "Simulator Kebijakan",
                  "Profil Wilayah", "Metodologi", "Ringkasan"]:
            tab(page, t).click()
            page.wait_for_timeout(3500)
        # --- kartu pembuka
        kartu(page, "awal", 7.5)
        # --- aplikasi
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(5500)
        a = Aktor(page)
        rec = Perekam(page, "app")
        adegan = []

        def mark(nama):
            adegan.append(dict(adegan=nama, t=round(time.time() - rec.t0, 2)))
            print(f"[{adegan[-1]['t']:6.1f}s] {nama}", flush=True)

        rec.mulai()
        page.wait_for_timeout(400)
        # 1 Ringkasan ------------------------------------------------------------------ ±30 s
        mark("Ringkasan — KPI & peta")
        a.gerak(260, 210, 0.9); a.jeda(600)
        a.jelajah([(470, 205), (990, 205), (1480, 205)], dur=0.5, diam=650)
        a.jelajah([("c_r_map", .78, .55), ("c_r_map", .62, .42), ("c_r_map", .25, .5)], dur=0.6, diam=1000)
        mark("Ringkasan — lapisan perkiraan satelit")
        a.klik(page.get_by_text("Perkiraan satelit", exact=True).first, tunggu=2600)
        a.jelajah([("c_r_map", .8, .55), ("c_r_map", .4, .55)], dur=0.6, diam=1000)
        mark("Ringkasan — kemiskinan tersembunyi (selisih)")
        a.klik(page.get_by_text("Selisih", exact=True).first, tunggu=2600)
        a.jelajah([("c_r_map", .82, .55), ("c_r_map", .3, .45), ("c_r_map", .55, .72)], dur=0.6, diam=1000)
        mark("Ringkasan — temuan utama")
        a.jelajah([("t_r_ins", .5, .2), ("t_r_ins", .5, .45), ("t_r_ins", .5, .7), ("t_r_ins", .5, .9), ("t_r_rek", .5, .5)],
                  dur=0.6, diam=1300)
        # 2 Masalah & Data -------------------------------------------------------------- ±14 s
        mark("Masalah & Data")
        a.klik(tab(page, "Masalah & Data"), tunggu=2600)
        a.jelajah([("t_m_mas", .5, .22), ("t_m_mas", .5, .5), ("t_m_mas", .5, .78), ("t_m_dat", .3, .45),
                   ("t_m_alur", .5, .6)], dur=0.6, diam=1100)
        # 3 Peta Radar ------------------------------------------------------------------- ±28 s
        mark("Peta Radar — animasi 2019→2026")
        a.klik(tab(page, "Peta Radar"), tunggu=3000)
        a.klik(page.get_by_text("Animasi 2019→2026").first, tunggu=3400)
        a.klik(page.get_by_text("▶ Putar 2019→2026").first, tunggu=500)
        a.gerak(700, 560, 1.0)
        a.jeda(8600)
        mark("Peta Radar — tipologi wajah kemiskinan")
        a.klik(page.get_by_text("Animasi 2019→2026").first, tunggu=2600)
        a.klik(page.locator(".st-key-t_p_ctrl [data-testid='stSelectbox'] .react-aria-ComboBox").first, tunggu=1000)
        a.klik(page.get_by_text("Analisis · Tipologi wajah kemiskinan").first, tunggu=3200)
        a.jelajah([("c_p_map", .82, .6), ("c_p_map", .45, .5), ("c_p_map", .2, .45)], dur=0.6, diam=1000)
        mark("Peta Radar — klik wilayah → profil")
        a.gerak(*(lambda b: (b["x"] + b["width"] * .30, b["y"] + b["height"] * .66))(page.locator(".st-key-c_p_map").first.bounding_box()), 0.7)
        page.mouse.down(); a.jeda(90); page.mouse.up(); a.jeda(3200)
        a.jelajah([("c_p_prof", .5, .3), ("c_p_prof", .6, .8)], dur=0.6, diam=1200)
        # 4 Lab Model -------------------------------------------------------------------- ±32 s
        mark("Lab Model — validasi 3 skenario")
        a.klik(tab(page, "Lab Model"), tunggu=3200)
        a.jelajah([(250, 235), (560, 235), (870, 235)], dur=0.45, diam=650)
        a.jelajah([("c_la_sc", .55, .45), ("c_la_sc", .3, .7), ("c_la_cmp", .5, .5), ("t_la_txt", .5, .5)], dur=0.6, diam=1100)
        mark("Lab Model — deteksi dini")
        a.klik(page.get_by_text("B · Deteksi dini sebelum rilis resmi").first, tunggu=3200)
        a.jelajah([("t_lb_tl", .2, .55), ("t_lb_tl", .45, .55), ("t_lb_tl", .7, .55), ("t_lb_tl", .92, .55), ("c_lb_sc", .4, .55),
                   ("c_lb_mae", .5, .5)], dur=0.55, diam=1000)
        mark("Lab Model — audit & AlphaEarth")
        a.klik(page.get_by_text("C · Audit & uji ketahanan").first, tunggu=3200)
        a.jelajah([("c_lc_perm", .5, .6), ("c_lc_up", .55, .55), ("c_lc_up", .55, .88), ("t_lc_txt", .5, .4)], dur=0.55, diam=1200)
        # 5 Mengapa Miskin? -------------------------------------------------------------- ±12 s
        mark("Mengapa Miskin? — SHAP & tipologi")
        a.klik(tab(page, "Mengapa Miskin?"), tunggu=3200)
        a.jelajah([("c_x_imp", .55, .25), ("c_x_imp", .55, .45), ("c_x_dep", .5, .5), ("c_x_share", .5, .6)], dur=0.55, diam=1100)
        # 6 Simulator -------------------------------------------------------------------- ±20 s
        mark("Simulator Kebijakan — kurva penargetan")
        a.klik(tab(page, "Simulator Kebijakan"), tunggu=3500)
        a.jelajah([(330, 210), (960, 210)], dur=0.5, diam=900)
        sl = page.locator(".st-key-t_s_ctl [data-testid='stSlider'] input[type=range]").first.locator("xpath=../..")
        a.seret(sl, 110, dur=1.8, tunggu=3200)
        a.jelajah([("c_s_kur", .45, .5), ("c_s_map", .7, .6), ("t_s_hasil", .5, .25), ("t_s_hasil", .5, .85)], dur=0.6, diam=1300)
        # 7 Prioritas -------------------------------------------------------------------- ±16 s
        mark("Prioritas & Rekomendasi — atur bobot")
        a.klik(tab(page, "Prioritas & Rekomendasi"), tunggu=3200)
        sl2 = page.locator(".st-key-t_q_bobot [data-testid='stSlider'] input[type=range]").nth(5).locator("xpath=../..")
        a.seret(sl2, 60, dur=1.4, tunggu=3400)
        a.jelajah([("c_q_map", .8, .55), ("t_q_tbl", .5, .35), ("t_q_rek", .15, .55), ("t_q_rek", .87, .55)], dur=0.6, diam=1100)
        # 8 Profil Wilayah --------------------------------------------------------------- ±18 s
        mark("Profil Wilayah — Asisten SATRIA")
        a.klik(tab(page, "Profil Wilayah"), tunggu=3400)
        a.jelajah([("t_w_nar", .5, .3), ("c_w_tren", .7, .5), ("c_w_shap", .7, .4)], dur=0.6, diam=1200)
        mark("Profil Wilayah — kemiskinan tersembunyi terbesar")
        a.klik(page.get_by_text("Kemiskinan tersembunyi terbesar").first, tunggu=3600)
        a.jelajah([("t_w_nar", .5, .35), ("c_w_peer", .6, .5), ("c_w_shap", .7, .35)], dur=0.6, diam=1300)
        # 9 Metodologi ------------------------------------------------------------------- ±8 s
        mark("Metodologi & AI disclosure")
        a.klik(tab(page, "Metodologi"), tunggu=2800)
        a.jelajah([("t_x_met", .5, .35), ("t_x_lim", .5, .75), ("t_x_src", .5, .4)], dur=0.6, diam=1300)
        mark("Kembali ke Ringkasan")
        a.klik(tab(page, "Ringkasan"), tunggu=3000)
        a.gerak(800, 520, 1.0); a.jeda(1500)
        mark("selesai")
        rec.selesai()
        (OUT / "adegan.json").write_text(json.dumps(adegan, ensure_ascii=False, indent=1))
        # --- kartu penutup
        kartu(page, "akhir", 7.5)
        br.close()


if __name__ == "__main__":
    sys.exit(main())

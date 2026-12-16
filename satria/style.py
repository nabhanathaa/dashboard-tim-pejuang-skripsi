# -*- coding: utf-8 -*-
"""Gaya visual SATRIA: header 'orbit malam' (navy-angkasa + emas), kartu putih, tinggi kartu mengikuti layar."""
import streamlit as st

from .core import FONT, GOLD, GRID, INK, INK2, LINE, MUTED, NAVY, ROYAL, TEAL

HDR = 8   # rem (= 128 px pada layar acuan 1600×900)


def pasang_css():
    st.html(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html {{ font-size: clamp(10.5px, min(1vw, 1.7778vh), 21px); }}
:root {{ --B: calc(100vh - {HDR}rem - 2.125rem); }}
html, body, .stApp, button, input, textarea, select {{ font-family: {FONT}; }}
.stApp {{ background: radial-gradient(68.75rem 32.5rem at 0% 0%, #e3ebf8 0%, rgba(227,235,248,0) 62%),
                      radial-gradient(56.25rem 32.5rem at 100% 100%, #f6ece0 0%, rgba(246,236,224,0) 60%),
                      linear-gradient(180deg, #eef2f8 0%, #f6f7fa 100%); }}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stSidebarCollapsedControl"], footer, #MainMenu {{ display:none !important; }}
[data-testid="stMainBlockContainer"] {{ padding: 0.625rem 1rem 0.5rem !important; max-width: 100% !important; }}
[data-testid="stVerticalBlock"] {{ gap: 0.625rem; }}
[data-testid="stHorizontalBlock"] {{ gap: 0.625rem; }}
[data-testid="stElementContainer"]:has(> .stHtml > style), [data-testid="stElementContainer"]:has(style:only-child) {{ display:none; }}

/* ---------- header: orbit malam ---------- */
.st-key-hdr {{ height:{HDR}rem; flex:none !important; position:relative; overflow:hidden; gap:0.375rem;
  background:
    radial-gradient(1.2px 1.2px at 12% 30%, rgba(255,255,255,.75) 50%, transparent 51%),
    radial-gradient(1px 1px at 22% 72%, rgba(255,255,255,.55) 50%, transparent 51%),
    radial-gradient(1.4px 1.4px at 36% 18%, rgba(255,255,255,.6) 50%, transparent 51%),
    radial-gradient(1px 1px at 47% 64%, rgba(255,255,255,.45) 50%, transparent 51%),
    radial-gradient(1.2px 1.2px at 58% 26%, rgba(255,255,255,.6) 50%, transparent 51%),
    radial-gradient(1px 1px at 69% 80%, rgba(255,255,255,.5) 50%, transparent 51%),
    radial-gradient(1.3px 1.3px at 81% 14%, rgba(255,255,255,.65) 50%, transparent 51%),
    radial-gradient(1px 1px at 92% 58%, rgba(255,255,255,.5) 50%, transparent 51%),
    linear-gradient(118deg, #050d24 0%, #0b2150 52%, #12357a 100%);
  border-radius: 1rem; padding: 0.625rem 1.125rem 0.5625rem; box-shadow: 0 0.75rem 1.875rem rgba(5,13,36,.32); }}
.st-key-hdr::before {{ content:""; position:absolute; right:-8.75rem; top:-13.125rem; width:35rem; height:35rem; border-radius:50%;
  border:1px solid rgba(245,184,61,.22); box-shadow: 0 0 0 2.875rem rgba(245,184,61,.04), 0 0 0 5.75rem rgba(20,184,166,.03);
  pointer-events:none; }}
.st-key-hdr::after {{ content:""; position:absolute; left:0; right:0; bottom:0; height:3px;
  background: linear-gradient(90deg, {GOLD} 0%, #fde3a7 30%, {TEAL} 62%, rgba(20,184,166,0) 92%); }}
.brand {{ display:flex; align-items:center; gap:0.875rem; position:relative; z-index:1; }}
.brand .logo {{ width:3.5rem; height:3.5rem; flex:none; }}
.brand .eyebrow {{ color:{GOLD}; font-size:.66rem; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }}
.brand .ttl {{ color:#fff; font-size:1.36rem; font-weight:800; letter-spacing:-.015em; line-height:1.15; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.brand .ttl em {{ font-style:normal; font-size:.96rem; font-weight:700; letter-spacing:-.005em; }}
.brand > div {{ min-width:0; }}
.brand .ttl span {{ color:{GOLD}; }}
.brand .sub {{ color:#b8c9e6; font-size:.74rem; margin-top:2px; }}
.brand .sub b {{ color:{GOLD}; font-weight:800; }}
.ident {{ text-align:right; line-height:1.22; position:relative; z-index:1; display:flex; gap:0.625rem; justify-content:flex-end; align-items:center; }}
.ident img {{ width:2.5rem; height:2.5rem; border-radius:50%; box-shadow:0 0 0 2px rgba(255,255,255,.18); }}
.ident .nm {{ color:#fff; font-weight:800; font-size:.86rem; }}
.ident .nim {{ color:#cfdcf2; font-size:.68rem; white-space:nowrap; }}
.ident .kp {{ color:{GOLD}; font-size:.62rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }}
.st-key-hdr [data-testid="stButtonGroup"] button {{ background: rgba(255,255,255,.06); color:#d7e3f6; border-color: rgba(255,255,255,.16);
  font-weight:600; min-height:2.125rem; padding: 2px 0.75rem; }}
.st-key-hdr [data-testid="stButtonGroup"] button:hover {{ background: rgba(255,255,255,.14); color:#fff; border-color: rgba(255,255,255,.32); }}
.st-key-hdr [data-testid="stButtonGroup"] button[aria-checked="true"] {{
  background: linear-gradient(180deg, #fff 0%, #fff6e3 100%) !important; color:{NAVY} !important; border-color:#fff !important;
  box-shadow: 0 2px 0.75rem rgba(245,184,61,.35); }}
.st-key-hdr [data-testid="stButtonGroup"] button[aria-checked="true"] * {{ color:{NAVY} !important; }}
.st-key-hdr [data-testid="stButtonGroup"] p {{ font-size:.82rem; }}
.st-key-hdr [data-baseweb="select"] > div {{ background: rgba(255,255,255,.96); border-color: rgba(255,255,255,.6); min-height:2.125rem; }}
.st-key-hdr [data-testid="stWidgetLabel"] {{ display:none; }}

/* ---------- kartu ---------- */
[class*="st-key-c_"], [class*="st-key-t_"] {{
  background:#fff; border:1px solid {LINE}; border-radius:0.875rem; padding: 0.625rem 0.875rem 0.5rem;
  box-shadow: 0 1px 2px rgba(15,42,74,.05), 0 0.625rem 1.5rem rgba(15,42,74,.06); overflow:hidden; gap:0.3125rem; }}
[class*="st-key-t_"] {{ overflow:auto; padding: 0.6875rem 0.9375rem 0.625rem; }}
[class*="st-key-c_"] > [data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]) {{ flex:1 1 0 !important; min-height:0 !important; height:auto !important; }}
[class*="st-key-c_"] [data-testid="stPlotlyChart"], [class*="st-key-c_"] [data-testid="stPlotlyChart"] > div {{ height:100% !important; }}
.kh {{ display:flex; align-items:center; justify-content:space-between; gap:0.5rem; }}
.kt {{ color:{INK}; font-weight:750; font-size:.95rem; letter-spacing:-.005em; line-height:1.25; }}
.ks {{ color:{INK2}; font-size:.76rem; line-height:1.38; margin-top:1px; }}
.chips {{ display:flex; gap:0.25rem; flex-wrap:wrap; justify-content:flex-end; }}
.chip {{ font-size:.62rem; font-weight:800; letter-spacing:.04em; color:#8a5a00; background:#fff4dc; border:1px solid #f6dfa6;
  padding:1px 0.4375rem; border-radius:62.4375rem; white-space:nowrap; }}
.chip.ai {{ color:#0b6b61; background:#e2f7f4; border-color:#b8ebe4; }}
.src {{ color:{MUTED}; font-size:.66rem; line-height:1.28; }}
.lbl {{ color:{INK2}; font-size:.68rem; font-weight:800; letter-spacing:.07em; text-transform:uppercase; margin:2px 0; }}
.txt, .txt p, .txt li, .txt span, .txt div {{ color:{INK}; font-size:.84rem; line-height:1.55; }}
.txt p {{ margin:.1rem 0 .4rem; }} .txt ul, .txt ol {{ margin:.1rem 0 .35rem; padding-left:1.1rem; }} .txt li {{ margin:.15rem 0; }}
.txt b {{ color:{NAVY}; }}
.txt.sm, .txt.sm p, .txt.sm li, .txt.sm span, .txt.sm div, .txt.sm a {{ font-size:.77rem; line-height:1.45; }}
.tbl.sm td, .tbl.sm th {{ font-size:.7rem; padding:.2rem .35rem; }}
.ins {{ display:flex; gap:0.625rem; align-items:flex-start; padding:0.4375rem 0; border-bottom:1px dashed {GRID}; }}
.ins:last-child {{ border-bottom:none; }}
.ins .no {{ flex:none; width:1.4375rem; height:1.4375rem; border-radius:50%; background:{NAVY}; color:{GOLD}; font-weight:800; font-size:.72rem;
  display:flex; align-items:center; justify-content:center; margin-top:1px; }}
.pill {{ display:inline-block; padding:1px 0.5rem; border-radius:62.4375rem; font-size:.68rem; font-weight:700; }}
.tbl {{ width:100%; border-collapse:collapse; font-size:.75rem; font-variant-numeric: tabular-nums; }}
.tbl th {{ text-align:left; color:{INK2}; font-weight:700; border-bottom:2px solid {LINE}; padding:0.3125rem 0.375rem; position:sticky; top:0; background:#fff; z-index:1; }}
.tbl td {{ border-bottom:1px solid {GRID}; padding:0.3125rem 0.375rem; vertical-align:top; color:{INK}; }}
.tbl td.n, .tbl th.n {{ text-align:right; }}
.tbl.one td, .tbl.one th {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:16rem; padding:.18rem .4rem; font-size:.72rem; }}
.tbl td.mut, .mut {{ color:{MUTED}; }}
.dot {{ display:inline-block; width:.6rem; height:.6rem; border-radius:50%; margin-right:.3rem; vertical-align:-.05rem; }}
.tbl a {{ color:{ROYAL}; text-decoration:none; }}
.bar {{ height:0.4375rem; background:{GRID}; border-radius:0.375rem; overflow:hidden; min-width:3.75rem; }} .bar > i {{ display:block; height:100%; border-radius:0.375rem; }}
.callout {{ border-left:0.25rem solid {GOLD}; background:#fffaf0; padding:0.5rem 0.75rem; border-radius:0 0.625rem 0.625rem 0; color:{INK}; font-size:.82rem; line-height:1.5; }}
.callout.teal {{ border-color:{TEAL}; background:#effbf9; }}
.callout.red {{ border-color:#c34517; background:#fff3ee; }}
.flow {{ display:flex; gap:0.5rem; align-items:stretch; flex-wrap:wrap; }}
.flow .st {{ flex:1 1 8.75rem; background:#f7f9fc; border:1px solid {LINE}; border-radius:0.75rem; padding:0.5625rem 0.6875rem; position:relative; }}
.flow .st b {{ display:block; color:{NAVY}; font-size:.8rem; margin-bottom:2px; }}
.flow .st span {{ color:{INK2}; font-size:.72rem; line-height:1.4; display:block; }}
.flow .st .k {{ color:{GOLD}; font-weight:800; font-size:.66rem; letter-spacing:.08em; }}
.tl {{ position:relative; display:flex; justify-content:space-between; margin:0.625rem 0.25rem 2px; }}
.tl::before {{ content:""; position:absolute; left:0; right:0; top:0.6875rem; height:3px; background:linear-gradient(90deg,{LINE},{GOLD},{TEAL}); border-radius:3px; }}
.tl .ev {{ position:relative; text-align:center; width:24%; }}
.tl .ev i {{ display:block; width:0.875rem; height:0.875rem; border-radius:50%; margin:0.25rem auto 0.375rem; background:#fff; border:3px solid {ROYAL}; }}
.tl .ev.g i {{ border-color:{GOLD}; }} .tl .ev.t i {{ border-color:{TEAL}; }} .tl .ev.r i {{ border-color:#c34517; }}
.tl .ev b {{ display:block; color:{NAVY}; font-size:.76rem; }} .tl .ev span {{ color:{INK2}; font-size:.7rem; line-height:1.35; display:block; }}
.rek {{ border:1px solid {LINE}; border-radius:0.75rem; padding:0.5rem 0.7rem; margin-bottom:0; background:#fff; height:100%; }}
.rek h4 {{ margin:0 0 0.25rem; font-size:.86rem; color:{NAVY}; display:flex; align-items:center; gap:0.5rem; }}
.rek h4 i {{ width:0.6875rem; height:0.6875rem; border-radius:3px; display:inline-block; }}
.rek p, .rek li {{ font-size:.78rem; color:{INK}; line-height:1.5; margin:.1rem 0; }}
.rek ul {{ margin:.1rem 0; padding-left:1.05rem; }}
.leg {{ display:flex; flex-wrap:wrap; gap:0.25rem 0.75rem; font-size:.72rem; color:{INK}; margin:2px 0 0; }}
.leg i {{ display:inline-block; width:0.6875rem; height:0.6875rem; border-radius:3px; margin-right:0.3125rem; vertical-align:-1px; }}

/* ---------- KPI ---------- */
.kpis {{ display:grid; gap:0.625rem; }}
.kpi {{ position:relative; background:#fff; border:1px solid {LINE}; border-radius:0.875rem; padding:0.625rem 0.8125rem 0.5625rem 1.0625rem; height:5.75rem;
  box-shadow: 0 1px 2px rgba(15,42,74,.05), 0 0.625rem 1.5rem rgba(15,42,74,.06); overflow:hidden; }}
.kpi::before {{ content:""; position:absolute; left:0; top:0; bottom:0; width:0.3125rem; background: var(--ac); }}
.kpi .kl {{ color:{INK2}; font-size:.66rem; font-weight:800; letter-spacing:.07em; text-transform:uppercase; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.kpi .kv {{ color:{NAVY}; font-size:1.6rem; font-weight:800; line-height:1.15; letter-spacing:-.02em; margin-top:3px; }}
.kpi .kv small {{ font-size:.85rem; color:{INK2}; font-weight:700; }}
.kpi .kd {{ color:{MUTED}; font-size:.69rem; line-height:1.3; }}

/* ---------- widget ---------- */
[data-testid="stDownloadButton"] button {{ background: linear-gradient(135deg, {ROYAL} 0%, #0d3b78 100%) !important; color:#fff !important;
  border:none !important; font-weight:700; min-height:2.375rem; box-shadow: 0 0.375rem 1rem rgba(31,95,191,.32); border-radius:0.625rem; }}
[data-testid="stDownloadButton"] button * {{ color:#fff !important; }}
[data-testid="stWidgetLabel"] p {{ font-size:.72rem !important; color:{INK2}; font-weight:700; }}
[data-testid="stButtonGroup"] p {{ font-size:.79rem; }}
div[data-baseweb="select"] > div {{ min-height:2.125rem; }}
[data-testid="stSlider"] {{ padding-bottom: 0; }}
.modebar-container {{ opacity:0; transition: opacity .2s; }} .js-plotly-plot:hover .modebar-container {{ opacity:1; }}

@media (max-width: 900px) {{
  html {{ font-size: 15px; }}
  :root {{ --B: 40rem; }}
  .st-key-hdr {{ height:auto !important; }} .kpi {{ height:auto; min-height:5.75rem; }}
  .brand .ttl {{ font-size:1.08rem; white-space:normal; }} .ident {{ justify-content:flex-start; text-align:left; }}
  [class*="st-key-c_"] {{ height: 27.5rem !important; }}
  [class*="st-key-t_"] {{ height:auto !important; max-height:none; }}
  .kpis {{ grid-template-columns: repeat(2, minmax(0,1fr)) !important; }}
  .st-key-hdr [data-testid="stButtonGroup"] > div {{ flex-wrap: wrap; }}
}}
</style>""")


def tinggi(peta):
    """Pasang tinggi kartu per tab: peta {key: css-height}."""
    st.html("<style>@media (min-width: 901px) {" + "\n".join(f".st-key-{k} {{height:{v} !important; flex:none !important;}}" for k, v in peta.items())
            + "}</style>")

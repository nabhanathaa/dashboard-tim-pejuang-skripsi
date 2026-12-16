# -*- coding: utf-8 -*-
"""Pembangun peta Plotly MapLibre yang ringan: GeoJSON statis dirujuk lewat URL, satu trace per peta."""
import numpy as np
import plotly.graph_objects as go

from .core import DIV, GEO_KAB, GEO_PROV, angka, cbar, pusat, step_cs

BASEMAP = "white-bg"


def _hover(D, extra):
    cd = np.c_[D["nama_pendek"].astype(str), D["provinsi"].astype(str), extra]
    return cd, "<b>%{customdata[0]}</b><br><span style='color:#7a8699'>%{customdata[1]}</span><br>%{customdata[2]}<extra></extra>"


def _fig(tr, D, view):
    fig = go.Figure(tr)
    fig.update_layout(map=dict(style=BASEMAP, **(view or pusat(D))), margin=dict(l=0, r=0, t=0, b=0),
                      paper_bgcolor="rgba(0,0,0,0)", clickmode="event+select", dragmode="pan",
                      hoverlabel=dict(bgcolor="white", bordercolor="#dbe2ec", font=dict(size=12)))
    return fig


def kelas(D, z_idx, labels, colors, ket, view=None, title=""):
    n = len(labels)
    cd, ht = _hover(D, ket)
    tr = go.Choroplethmap(geojson=GEO_KAB, featureidkey="properties.kode_bps", locations=D.kode_str, z=z_idx,
                          zmin=-.5, zmax=n - .5, colorscale=step_cs(colors[:n]),
                          marker=dict(opacity=.94, line=dict(width=.35, color="white")),
                          selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.5)),
                          customdata=cd, hovertemplate=ht,
                          colorbar=cbar(title, tickvals=list(range(n)), ticktext=labels, len=min(.9, .07 * n + .12), thickness=12))
    return _fig(tr, D, view)


def kontinu(D, col, cs, zmin, zmax, ket, view=None, title=""):
    cd, ht = _hover(D, ket)
    tr = go.Choroplethmap(geojson=GEO_KAB, featureidkey="properties.kode_bps", locations=D.kode_str, z=D[col],
                          zmin=zmin, zmax=zmax, colorscale=cs, marker=dict(opacity=.94, line=dict(width=.35, color="white")),
                          selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.5)),
                          customdata=cd, hovertemplate=ht, colorbar=cbar(title, len=.5))
    return _fig(tr, D, view)


def divergen(D, col, rng, ket, view=None, title=""):
    return kontinu(D, col, DIV, -rng, rng, ket, view, title)


def kategori(D, col, cmap, ket, view=None):
    labels = list(cmap)
    idx = D[col].map({k: i for i, k in enumerate(labels)}).astype(float)
    n = len(labels)
    cd, ht = _hover(D, ket)
    tr = go.Choroplethmap(geojson=GEO_KAB, featureidkey="properties.kode_bps", locations=D.kode_str, z=idx,
                          zmin=-.5, zmax=n - .5, colorscale=step_cs(list(cmap.values())),
                          marker=dict(opacity=.94, line=dict(width=.35, color="white")),
                          selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.5)),
                          customdata=cd, hovertemplate=ht, showscale=False)
    return _fig(tr, D, view)


def kuantil(s, k=5, d=1):
    s = s.astype(float)
    b = sorted(set(np.round(np.nanquantile(s, np.linspace(0, 1, k + 1))[1:], 6)))
    b[-1] = s.max()
    lo = [s.min()] + b[:-1]
    labels = [f"{angka(a, d)}–{angka(c, d)}" for a, c in zip(lo, b)]
    idx = np.searchsorted(b, s.values, side="left").clip(0, len(b) - 1)
    return idx.astype(float), labels


def ambang(s, edges, d=0, unit="%"):
    """kelas dengan ambang tetap (mis. P0: <5, 5–10, 10–15, 15–20, 20–30, ≥30) — sebanding antartahun"""
    idx = np.searchsorted(edges, s.values, side="right").astype(float)
    labels = [f"< {angka(edges[0], d)}{unit}"] + [f"{angka(a, d)}–{angka(b, d)}{unit}" for a, b in zip(edges[:-1], edges[1:])] + \
             [f"≥ {angka(edges[-1], d)}{unit}"]
    return idx, labels


def animasi(D, tahun, edges, colors, title="P0 (%)"):
    """Peta beranimasi (tombol ▶) — kelas ambang tetap agar warna sebanding antartahun."""
    from .core import angka as _a
    n = len(edges) + 1
    labels = [f"< {_a(edges[0], 0)}%"] + [f"{_a(a, 0)}–{_a(b, 0)}%" for a, b in zip(edges[:-1], edges[1:])] + [f"≥ {_a(edges[-1], 0)}%"]

    def tr(t):
        z = np.searchsorted(edges, D[f"p0_{t}"].values, side="right").astype(float)
        cd = np.c_[D.nama_pendek.astype(str), D.provinsi.astype(str), D[f"p0_{t}"].map(lambda v: _a(v)).values]
        return go.Choroplethmap(geojson=GEO_KAB, featureidkey="properties.kode_bps", locations=D.kode_str, z=z, zmin=-.5,
                                zmax=n - .5, colorscale=step_cs(colors[:n]), marker=dict(opacity=.94, line=dict(width=.35, color="white")),
                                customdata=cd, hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>P0 " + str(t) +
                                ": <b>%{customdata[2]}%</b><extra></extra>",
                                colorbar=cbar(title, tickvals=list(range(n)), ticktext=labels, len=min(.9, .07 * n + .12), thickness=12))
    fig = go.Figure(data=[tr(tahun[0])], frames=[go.Frame(data=[tr(t)], name=str(t)) for t in tahun])
    langkah = [dict(method="animate", label=str(t), args=[[str(t)], dict(mode="immediate", frame=dict(duration=900, redraw=True),
                                                                           transition=dict(duration=0))]) for t in tahun]
    fig.update_layout(
        map=dict(style=BASEMAP, **pusat(D)), margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
        updatemenus=[dict(type="buttons", showactive=False, x=.01, y=.99, xanchor="left", yanchor="top", direction="left",
                          pad=dict(r=6, t=4), bgcolor="white", bordercolor="#dbe2ec", font=dict(size=12),
                          buttons=[dict(label="▶ Putar 2019→2026", method="animate",
                                        args=[None, dict(frame=dict(duration=1100, redraw=True), fromcurrent=True, transition=dict(duration=0))]),
                                   dict(label="❚❚", method="animate", args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False))])])],
        sliders=[dict(active=0, x=.22, y=.99, xanchor="left", yanchor="top", len=.6, pad=dict(t=0, b=0), font=dict(size=11),
                      currentvalue=dict(prefix="Maret ", font=dict(size=13, color="#07142f"), xanchor="left"), steps=langkah)],
    )
    return fig

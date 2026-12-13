"""Utilitaires communs des visualisations : palette, polices, enregistrement PNG + SVG, registre des figures,
Sankey, treemap, cascade (waterfall) et boites/fleches pour les diagrammes. Tout est vectoriel (SVG) en plus du PNG."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle, FancyArrowPatch, Circle
from matplotlib.path import Path as MPath

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
DELIV = HERE.parent / "Photovoltaic_Project_Finance"
VIZ = DELIV / "03_Visualisations"
R = json.loads((OUT / "results.json").read_text(encoding="utf-8"))
NAMES = ["A · Corporate", "B · SPV", "C · Prêt vert"]

# palette imposee par le cahier des charges
NUIT, PETROLE, VERT, TURQ, SOLEIL, ROUGE, GRIS, BLANC = "#0B1220", "#0F4C5C", "#10B981", "#06B6D4", "#FBBF24", "#EF4444", "#F1F5F9", "#FFFFFF"
ENC = "#334155"      # texte secondaire
SCOL = {NAMES[0]: PETROLE, NAMES[1]: SOLEIL, NAMES[2]: VERT}

plt.rcParams.update({
    "font.family": "Calibri", "font.size": 10.5, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.labelcolor": ENC, "axes.edgecolor": "#CBD5E1", "xtick.color": ENC, "ytick.color": ENC, "text.color": NUIT,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#E2E8F0", "grid.linewidth": 0.7,
    "axes.axisbelow": True, "legend.frameon": False, "figure.dpi": 100, "svg.fonttype": "none", "axes.titlepad": 10,
    "figure.facecolor": BLANC, "axes.facecolor": BLANC, "savefig.facecolor": BLANC,
})

FIGS = []          # registre : alimente le rapport, la presentation et la liste des figures


def fr(x, d=2, signe=False):
    if x is None:
        return "—"
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
    return ("+" + s if signe and x > 0 else s).replace("-", "−")


def mdh(x, d=2):
    return fr(x / 1e6, d)


def pc(x, d=1, signe=False):
    return fr(x * 100, d, signe) + " %"


def save(fig, fid, rep, fname, title, caption, source, usage="rapport"):
    """Enregistre PNG (200 dpi) + SVG, ajoute la source en pied de figure et inscrit la figure au registre."""
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    fw, fh = fig.get_size_inches()
    fig.text(bb.x0 / fw, bb.y0 / fh - 0.012, "Source : " + source, fontsize=7.6, color="#64748B", ha="left", va="top")
    d = VIZ / rep
    d.mkdir(parents=True, exist_ok=True)
    (VIZ / "SVG").mkdir(parents=True, exist_ok=True)
    png, svg = d / f"{fname}.png", VIZ / "SVG" / f"{fname}.svg"
    fig.savefig(png, dpi=200, bbox_inches="tight", pad_inches=0.15)
    fig.savefig(svg, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    FIGS.append(dict(id=fid, rep=rep, fichier=fname, png=str(png.relative_to(DELIV)), svg=str(svg.relative_to(DELIV)),
                     titre=title, legende=caption, source=source, usage=usage))


def dump_registry():
    """Fusionne avec le registre existant (une entree par id) : chaque script de graphiques complete le fichier."""
    p = OUT / "figures.json"
    cur = {f["id"]: f for f in json.loads(p.read_text(encoding="utf-8"))} if p.exists() else {}
    for f in FIGS:
        cur[f["id"]] = f
    p.write_text(json.dumps(sorted(cur.values(), key=lambda f: f["id"]), ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------------------- cascade
def waterfall(ax, labels, vals, total_idx=(), colors=None, fmt=lambda v: fr(v, 2), ylabel="", pos=VERT, neg=ROUGE, tot=PETROLE):
    cum, bottoms, heights, cols = 0.0, [], [], []
    for i, v in enumerate(vals):
        if i in total_idx:
            bottoms.append(0.0); heights.append(v); cols.append(tot); cum = v
        else:
            bottoms.append(cum if v >= 0 else cum + v); heights.append(abs(v)); cols.append(pos if v >= 0 else neg); cum += v
    ax.bar(range(len(vals)), heights, bottom=bottoms, color=colors or cols, width=0.62, zorder=3)
    run = 0.0
    for i, v in enumerate(vals):
        top = bottoms[i] + heights[i]
        ax.text(i, top + (max(heights) * 0.02), fmt(v), ha="center", va="bottom", fontsize=9, color=NUIT, fontweight="bold")
        if i < len(vals) - 1:
            lvl = v if i in total_idx else (run + v)
            run = lvl
            ax.plot([i + 0.31, i + 1 - 0.31], [lvl, lvl], color="#94A3B8", lw=0.8, zorder=2)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel(ylabel)
    ax.grid(axis="x", visible=False)


# ---------------------------------------------------------------------------- sankey
def sankey(ax, nodes, links, colors=None, node_w=0.035, pad=0.03, unit="", fmt=lambda v: fr(v, 1), label_size=9.5, xlabels=None, label_gap=0.085):
    """nodes : liste de (id, colonne, libelle). links : (src, dst, valeur, couleur).
    Disposition en colonnes, hauteurs proportionnelles aux flux. Courbes de Bezier."""
    ids = [n[0] for n in nodes]
    col = {n[0]: n[1] for n in nodes}
    lab = {n[0]: n[2] for n in nodes}
    outv = {i: 0.0 for i in ids}
    inv = {i: 0.0 for i in ids}
    for s, d, v, _ in links:
        outv[s] += v
        inv[d] += v
    tot = {i: max(outv[i], inv[i]) for i in ids}
    ncol = max(col.values()) + 1
    scale = 1.0
    colh = {c: sum(tot[i] for i in ids if col[i] == c) for c in range(ncol)}
    mx = max(colh.values())
    gaps = {c: pad * max(1, sum(1 for i in ids if col[i] == c) - 1) for c in range(ncol)}
    scale = (1 - max(gaps.values())) / mx
    pos = {}
    for c in range(ncol):
        members = [i for i in ids if col[i] == c]
        h_total = sum(tot[i] for i in members) * scale + pad * (len(members) - 1)
        y = (1 - h_total) / 2 + h_total
        for i in members:
            h = tot[i] * scale
            y -= h
            pos[i] = [c / (ncol - 1) * (1 - node_w), y, h, 0.0, 0.0]       # x, ybas, h, offset sortie, offset entree
            y -= pad
    for i in ids:
        x, y, h = pos[i][0], pos[i][1], pos[i][2]
        ax.add_patch(Rectangle((x, y), node_w, h, color=NUIT, zorder=4))
    for s, d, v, c in links:
        hs = v * scale
        xs = pos[s][0] + node_w
        ys = pos[s][1] + pos[s][2] - pos[s][3] - hs
        pos[s][3] += hs
        xd = pos[d][0]
        yd = pos[d][1] + pos[d][2] - pos[d][4] - hs
        pos[d][4] += hs
        xm = (xs + xd) / 2
        verts = [(xs, ys), (xm, ys), (xm, yd), (xd, yd), (xd, yd + hs), (xm, yd + hs), (xm, ys + hs), (xs, ys + hs), (xs, ys)]
        codes = [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4, MPath.LINETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4, MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(verts, codes), facecolor=c, edgecolor="none", alpha=0.55, zorder=2))
    for c in range(ncol):
        items = sorted(((pos[i][1] + pos[i][2] / 2, i) for i in ids if col[i] == c), reverse=True)
        placed = []
        for yc, i in items:
            placed.append(yc if not placed else min(yc, placed[-1] - label_gap))
        if placed and placed[-1] < 0.02:
            shift = 0.02 - placed[-1]
            placed = [p + shift for p in placed]
        for (yc, i), yl in zip(items, placed):
            x, h = pos[i][0], pos[i][2]
            txt = f"{lab[i]}\n{fmt(tot[i])} {unit}".strip()
            if c == 0:
                ax.text(x - 0.008, yc, txt, ha="right", va="center", fontsize=label_size, color=NUIT)
            else:
                ax.text(x + node_w + 0.008, yl, txt, ha="left", va="center", fontsize=label_size, color=NUIT)
                if abs(yl - yc) > 0.012:
                    ax.plot([x + node_w, x + node_w + 0.006], [yc, yl], color="#64748B", lw=0.7, zorder=5)
    ax.set_xlim(-0.30, 1.30)
    ax.set_ylim(-0.02, 1.02)
    ax.axis("off")
    ax.grid(False)


# ---------------------------------------------------------------------------- treemap
def treemap(ax, items, colors, fmt=lambda v: fr(v, 2), label_min=0.05, fs=9.5):
    """items : [(libelle, valeur)] ; decoupage alterne. Les postes trop petits pour etre etiquetes sont renvoyes."""
    items = sorted([i for i in items if i[1] > 0], key=lambda x: -x[1])
    tot = sum(v for _, v in items)
    x, y, w, h = 0.0, 0.0, 1.0, 1.0
    horizontal, k, small = True, 0, []
    rem = items[:]
    while rem:
        lab, v = rem[0]
        share = v / sum(vv for _, vv in rem)
        if len(rem) == 1:
            rx, ry, rw, rh = x, y, w, h
        elif horizontal:
            rw = w * share
            rx, ry, rh = x, y, h
            x += rw
            w -= rw
        else:
            rh = h * share
            rx, ry, rw = x, y, w
            y += rh
            h -= rh
        c = colors[k % len(colors)]
        ax.add_patch(Rectangle((rx, ry), rw, rh, facecolor=c, edgecolor=BLANC, lw=3))
        if rw * rh >= label_min and rw > 0.16 and rh > 0.14:
            ax.text(rx + rw / 2, ry + rh / 2, f"{lab}\n{fmt(v)}\n" + fr(v / tot * 100, 1) + " %", ha="center", va="center", fontsize=fs,
                    color=BLANC if c in (PETROLE, NUIT, VERT, ROUGE, "#64748B") else NUIT, fontweight="bold")
        else:
            small.append((lab, v, c))
        rem.pop(0)
        horizontal = not horizontal
        k += 1
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.invert_yaxis()
    ax.axis("off")
    ax.grid(False)
    return small


# ---------------------------------------------------------------------------- diagrammes (boites et fleches)
def new_diagram(w=12, h=6.2):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * h / w)
    ax.axis("off")
    ax.grid(False)
    ax.set_aspect("equal")
    return fig, ax


def box(ax, x, y, w, h, text, fc=GRIS, ec=PETROLE, tc=NUIT, fs=9.2, bold=False, lw=1.3, r=1.2, ha="center", sub=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=3))
    if sub:
        ax.text(x + w / 2, y + h * 0.64, text, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", zorder=4)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=fs - 1.6, color=ENC if tc == NUIT else tc, zorder=4)
    else:
        ax.text(x + (w / 2 if ha == "center" else 1.2), y + h / 2, text, ha=ha, va="center", fontsize=fs, color=tc,
                fontweight="bold" if bold else "normal", zorder=4, linespacing=1.25)


def arrow(ax, x1, y1, x2, y2, color=ENC, lw=1.3, style="-|>", label=None, ls="-", rad=0.0, fs=8, lx=0, ly=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=11, color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=2, shrinkA=0, shrinkB=0))
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly + 1.0, label, ha="center", va="bottom", fontsize=fs, color=ENC, zorder=5,
                bbox=dict(fc=BLANC, ec="none", pad=0.6, alpha=0.9))

"""Rendu d'un Doc en HTML puis en PDF (Chromium headless). Table des matieres a numeros de page : deux passes."""
import subprocess
import re
import json
from pathlib import Path
from html import escape
import fitz
from PIL import Image
from docmodel import *

HERE = Path(__file__).resolve().parent
DELIV = HERE.parent / "Photovoltaic_Project_Finance"
IMG = HERE / "out" / "img"
IMG.mkdir(parents=True, exist_ok=True)
CHROME = "C:/Users/User/AppData/Local/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe"
PETROLE, NUIT, VERT = "#0F4C5C", "#0B1220", "#10B981"


def img_path(rel):
    """Chemin absolu d'une image ; les captures PNG lourdes sont converties en JPEG reduit (cache)."""
    if str(rel).split("/")[0] in ("Dashboard", "Financial_Model", "Simulation"):
        rel = "04_Application_Screenshots/" + str(rel)
    p = (DELIV / rel) if not Path(rel).is_absolute() else Path(rel)
    if "04_Application_Screenshots" in str(p):
        q = IMG / (p.stem + ".jpg")
        if not q.exists() or q.stat().st_mtime < p.stat().st_mtime:
            im = Image.open(p).convert("RGB")
            im.thumbnail((1700, 2400))
            im.save(q, quality=86, optimize=True)
        return q
    return p


CSS = f"""
@page {{ size: A4; margin: 22mm 18mm 20mm 18mm;
  @top-right {{ content: string(runtitle); font: 8pt Calibri, sans-serif; color: #64748B; }}
  @top-left {{ content: "Montage financier et viabilité d’un projet photovoltaïque"; font: 8pt Calibri, sans-serif; color: #64748B; }}
  @bottom-center {{ content: "Page " counter(page) " / " counter(pages); font: 8.5pt Calibri, sans-serif; color: #64748B; }} }}
@page :first {{ margin: 0; @top-right {{ content: none }} @top-left {{ content: none }} @bottom-center {{ content: none }} }}
* {{ box-sizing: border-box; }}
html {{ font: 10.5pt/1.42 Calibri, "Segoe UI", sans-serif; color: #0F172A; }}
body {{ margin: 0; }}
h1, h2, h3 {{ font-family: Calibri, sans-serif; color: {PETROLE}; page-break-after: avoid; white-space: pre-wrap; }}
h1 {{ font-size: 22pt; margin: 0 0 14pt; padding-bottom: 6pt; border-bottom: 3px solid {VERT}; string-set: runtitle content(); }}
h1.np {{ break-before: page; }}
h2 {{ font-size: 14.5pt; margin: 18pt 0 6pt; }}
h3 {{ font-size: 11.5pt; margin: 12pt 0 4pt; color: #1E293B; }}
p {{ margin: 0 0 7pt; text-align: justify; hyphens: auto; }}
ul, ol {{ margin: 0 0 8pt; padding-left: 16pt; }} li {{ margin-bottom: 2.5pt; }}
code {{ font: 9pt Consolas, monospace; background: #F1F5F9; padding: 0 2pt; border-radius: 2pt; }}
table {{ border-collapse: collapse; width: 100%; margin: 4pt 0 4pt; font-size: 8.8pt; }}
table.small {{ font-size: 7.6pt; }}
th {{ background: {PETROLE}; color: #fff; font-weight: 600; padding: 3.5pt 5pt; text-align: left; vertical-align: bottom; }}
td {{ padding: 3pt 5pt; border-bottom: 0.5pt solid #CBD5E1; vertical-align: top; }}
tr:nth-child(even) td {{ background: #F8FAFC; }}
tr.hl td {{ background: #FEF3C7 !important; font-weight: 600; }}
thead {{ display: table-header-group; }} tr {{ break-inside: avoid; }}
td.r, th.r {{ text-align: right; font-variant-numeric: tabular-nums; }} td.c, th.c {{ text-align: center; }}
.cap {{ font-size: 9.2pt; font-weight: 700; color: {PETROLE}; margin: 10pt 0 3pt; break-after: avoid; }}
.note {{ font-size: 8pt; color: #475569; margin: 2pt 0 9pt; text-align: left; }}
figure {{ margin: 8pt 0 10pt; break-inside: avoid; }}
figure img {{ width: 100%; display: block; max-height: 205mm; object-fit: contain; }}
figure.shot img {{ max-height: 150mm; }}
figcaption {{ font-size: 8.8pt; color: #334155; margin-top: 3pt; }}
figcaption b.t {{ color: {PETROLE}; }}
figcaption .src {{ color: #64748B; font-size: 7.8pt; }}
.shotinfo {{ width: 100%; font-size: 8.3pt; margin-top: 3pt; }}
.shotinfo td {{ border: 0.5pt solid #CBD5E1; background: #F8FAFC !important; width: 50%; }}
.eq {{ display: flex; align-items: center; justify-content: space-between; margin: 7pt 10pt 9pt; break-inside: avoid; }}
.eq math {{ font-family: "Cambria Math", serif; font-size: 12pt; margin: 0 auto; }} .eq .n {{ font-size: 10pt; }}
.box {{ border-left: 4px solid {VERT}; background: #F0FDF4; padding: 6pt 10pt; margin: 8pt 0 10pt; break-inside: avoid; font-size: 9.6pt; }}
.box.warn {{ border-color: #F59E0B; background: #FFFBEB; }} .box.bad {{ border-color: #EF4444; background: #FEF2F2; }} .box.info {{ border-color: #06B6D4; background: #ECFEFF; }}
.box .bt {{ font-weight: 700; color: {PETROLE}; margin-bottom: 2pt; }} .box p {{ margin: 0 0 3pt; text-align: left; }}
.cover {{ height: 296mm; width: 210mm; background: linear-gradient(160deg, {NUIT} 0%, #0B2B38 55%, {PETROLE} 100%); color: #fff; padding: 38mm 24mm 20mm; page-break-after: always; position: relative; overflow: hidden; }}
.cover .sun {{ position: absolute; right: -40mm; top: -40mm; width: 140mm; height: 140mm; border-radius: 50%; background: radial-gradient(circle, rgba(251,191,36,.55), rgba(251,191,36,0) 68%); }}
.cover .tag {{ font-size: 10.5pt; letter-spacing: .18em; text-transform: uppercase; color: #FBBF24; }}
.cover .ttl {{ font-size: 33pt; font-weight: 700; line-height: 1.12; color: #fff; margin: 10mm 0 5mm; }}
.cover .sub {{ font-size: 15pt; color: #CBD5E1; max-width: 150mm; line-height: 1.3; }}
.cover .bar {{ width: 28mm; height: 3px; background: #10B981; margin: 12mm 0; }}
.cover .meta {{ position: absolute; left: 24mm; bottom: 22mm; font-size: 10.5pt; line-height: 1.7; color: #E2E8F0; }}
.cover .meta b {{ color: #FBBF24; font-weight: 600; }}
.toc {{ font-size: 10pt; }} .toc .l {{ display: flex; align-items: baseline; margin: 1.6pt 0; }}
.toc .l .d {{ flex: 1; border-bottom: 1px dotted #94A3B8; margin: 0 4pt; transform: translateY(-2pt); }}
.toc .l1 {{ font-weight: 700; margin-top: 7pt; color: {PETROLE}; }} .toc .l2 {{ margin-left: 14pt; font-size: 9.6pt; }}
.toc a, .lst a {{ color: inherit; text-decoration: none; }}
.lst .l {{ display: flex; align-items: baseline; margin: 1.4pt 0; font-size: 9.4pt; }} .lst .l .d {{ flex: 1; border-bottom: 1px dotted #94A3B8; margin: 0 4pt; transform: translateY(-2pt); }}
.marker {{ color: #fff; font-size: 1px; line-height: 1px; }}
.abstract p {{ text-align: justify; }}
"""


def _cellhtml(v):
    return inline_html(str(v))


def render_html(doc, pages=None, meta_extra=None):
    """pages : dict {id: numero} pour la table des matieres (deuxieme passe)."""
    pages = pages or {}
    m = doc.meta
    out = ["<!doctype html><html lang='fr'><head><meta charset='utf-8'><title>%s</title><style>%s</style></head><body>" % (escape(doc.title), CSS)]
    out.append(f"<section class='cover'><div class='sun'></div><div class='tag'>{escape(m.get('tag', ''))}</div><div class='ttl'>{escape(doc.title)}</div>"
               f"<div class='bar'></div><div class='sub'>{escape(doc.subtitle)}</div>"
               f"<div class='meta'>{'<br>'.join('<b>%s</b>  %s' % (escape(k), escape(v)) for k, v in m.get('lines', []))}</div></section>")
    hn = 0
    heads = []
    toc_done = False
    for b in doc.blocks:
        t = b["t"]
        if t == "h":
            hn += 1
            b["id"] = f"h{hn}"
            lab = (b["num"] + " ") if b["num"] else ""
            cls = " class='np'" if b["newpage"] and b["level"] == 1 else ""
            plain = re.sub(r"[*^_{}`]", "", lab + b["text"])
            out.append(f"<h{b['level']} id='h{hn}'{cls} aria-label='{escape(plain, quote=True)}'>{escape(lab)}{inline_html(b['text'])}</h{b['level']}>")
            heads.append(b)
        elif t == "p":
            out.append(f"<p class='{b['cls']}'>{inline_html(b['text'])}</p>")
        elif t in ("ul", "ol"):
            out.append(f"<{t}>" + "".join(f"<li>{inline_html(i)}</li>" for i in b["items"]) + f"</{t}>")
        elif t == "table":
            ws = b["widths"]
            al = b["align"] or ["l"] * len(b["header"])
            if b["caption"]:
                out.append(f"<div class='cap' id='tab{b['n']}'>Tableau {b['n']} — {inline_html(b['caption'])}</div>")
            out.append("<table class='%s'>" % ("small" if b["small"] else ""))
            if ws:
                out.append("<colgroup>" + "".join(f"<col style='width:{w}%'>" for w in ws) + "</colgroup>")
            out.append("<thead><tr>" + "".join(f"<th class='{al[i]}'>{_cellhtml(h)}</th>" for i, h in enumerate(b["header"])) + "</tr></thead><tbody>")
            for ri, row in enumerate(b["rows"]):
                cls = "hl" if ri in b["hl"] or (b["bold_last"] and ri == len(b["rows"]) - 1) else ""
                out.append(f"<tr class='{cls}'>" + "".join(f"<td class='{al[i]}'>{_cellhtml(c)}</td>" for i, c in enumerate(row)) + "</tr>")
            out.append("</tbody></table>")
            if b["note"]:
                out.append(f"<div class='note'>{inline_html(b['note'])}</div>")
        elif t == "fig":
            f = b["f"]
            wd = int(b["width"] * 100)
            out.append(f"<figure id='fig{b['n']}'><img style='width:{wd}%;margin:auto' src='file:///{img_path(f['png']).as_posix()}' alt='{escape(f['titre'])}'>"
                       f"<figcaption><b class='t'>Figure {b['n']} — {escape(f['titre'])}.</b> {inline_html(f['legende'])} <span class='src'>Source : {escape(f['source'])}.</span></figcaption></figure>")
        elif t == "shot":
            s = b["s"]
            pr = "<br>".join(f"{escape(k.replace('_', ' '))} : <b>{escape(str(v))}</b>" for k, v in s["parametres"].items() if v not in (None, 0) or k in ("choc_production_pct", "choc_tarif_pct"))
            rs = "<br>".join(escape(x) for x in (s.get("indicateurs_affiches") or [])[:6]) or escape(s.get("statistiques_affichees", "—"))
            out.append(f"<figure class='shot' id='fig{b['n']}'><img src='file:///{img_path(s['dossier'] + '/' + s['fichier']).as_posix()}' alt='{escape(s['titre'])}' style='border:1px solid #CBD5E1'>"
                       f"<figcaption><b class='t'>Figure {b['n']} — Capture : {escape(s['titre'])}.</b> {escape(s['legende'])} {escape(s['description'])} <span class='src'>Source : capture de l’application (dist/site.html), 13/12/2026.</span></figcaption>"
                       f"<table class='shotinfo'><tr><td><b>Paramètres utilisés</b><br>{pr}</td><td><b>Résultats affichés</b><br>{rs}</td></tr></table>"
                       f"<p class='note'><b>Interprétation financière.</b> {inline_html(b['interp'])}</p></figure>")
        elif t == "eq":
            out.append(f"<div class='eq'><span></span><math display='block'>{mathml(b['math'])}</math><span class='n'>({b['n']})</span></div>")
        elif t == "box":
            out.append(f"<div class='box {b['kind']}'><div class='bt'>{inline_html(b['title'])}</div><p>{inline_html(b['text'])}</p></div>")
        elif t == "pb":
            out.append("<div style='break-after:page'></div>")
        elif t == "toc":
            out.append("<h1 class='np' style='string-set:runtitle \"Table des matières\"'>Table des matières</h1><div class='toc'>@@TOC@@</div>")
        elif t == "lof":
            out.append("<h1 class='np' style='string-set:runtitle \"Liste des figures\"'>Liste des figures</h1><div class='lst'>@@LOF@@</div>")
        elif t == "lot":
            out.append("<h1 class='np' style='string-set:runtitle \"Liste des tableaux\"'>Liste des tableaux</h1><div class='lst'>@@LOT@@</div>")
        elif t == "marker":
            out.append("<span class='marker'>BODYSTARTMARK</span>")
        elif t == "html":
            out.append(b["html"])
    body = "".join(out)
    # listes automatiques
    toc = []
    for h in doc.headings(2):
        lab = (h["num"] + " ") if h["num"] else ""
        pg = pages.get(h["id"], "")
        toc.append(f"<div class='l l{h['level']}'><a href='#{h['id']}'>{escape(lab)}{inline_html(h['text'])}</a><span class='d'></span><span>{pg}</span></div>")
    figs = [b for b in doc.blocks if b["t"] in ("fig", "shot")]
    lof = "".join(f"<div class='l'><a href='#fig{b['n']}'>Figure {b['n']} — {escape(b['f']['titre'] if b['t'] == 'fig' else 'Capture : ' + b['s']['titre'])}</a><span class='d'></span><span>{pages.get('fig%d' % b['n'], '')}</span></div>" for b in figs)
    tabs = [b for b in doc.blocks if b["t"] == "table" and b["caption"]]
    lot = "".join(f"<div class='l'><a href='#tab{b['n']}'>Tableau {b['n']} — {inline_html(b['caption'])}</a><span class='d'></span><span>{pages.get('tab%d' % b['n'], '')}</span></div>" for b in tabs)
    body = body.replace("@@TOC@@", "".join(toc)).replace("@@LOF@@", lof).replace("@@LOT@@", lot)
    return body + "</body></html>"


def html_to_pdf(html_path, pdf_path):
    js = HERE / "render_pdf.mjs"
    r = subprocess.run(["node", str(js), str(html_path), str(pdf_path)], capture_output=True, text=True, encoding="utf-8", cwd=str(HERE))
    if r.returncode != 0:
        raise RuntimeError(r.stderr + r.stdout)


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ").replace("\u202f", " ")).strip()


def find_pages(pdf_path, doc):
    """Deuxieme passe : page de chaque titre, figure et tableau (apres le marqueur de debut du corps)."""
    d = fitz.open(str(pdf_path))
    txt = [norm(p.get_text()) for p in d]
    start = next((i for i, t in enumerate(txt) if "BODYSTARTMARK" in t), 0)
    pages, cur = {}, start
    for b in doc.blocks:
        if b["t"] == "h":
            key = norm((b["num"] + " " if b["num"] else "") + re.sub(r"[*^_{}`]", "", b["text"]))
            for i in range(cur, len(txt)):
                if key[:60] in txt[i]:
                    pages[b["id"]] = i + 1
                    cur = i
                    break
        elif b["t"] in ("fig", "shot"):
            key = f"Figure {b['n']} —"
            for i in range(cur, len(txt)):
                if key in txt[i]:
                    pages[f"fig{b['n']}"] = i + 1
                    break
        elif b["t"] == "table" and b["caption"]:
            key = f"Tableau {b['n']} —"
            for i in range(cur, len(txt)):
                if key in txt[i]:
                    pages[f"tab{b['n']}"] = i + 1
                    break
    return pages, len(d)


def build_pdf(doc, pdf_path, html_path):
    html_path = Path(html_path)
    html_path.write_text(render_html(doc), encoding="utf-8")
    html_to_pdf(html_path, pdf_path)
    pages, n = find_pages(pdf_path, doc)
    html_path.write_text(render_html(doc, pages), encoding="utf-8")
    html_to_pdf(html_path, pdf_path)
    pages2, n2 = find_pages(pdf_path, doc)
    if pages2 != pages:                      # la table des matieres a ete remplie : la pagination peut avoir bouge d'une page
        html_path.write_text(render_html(doc, pages2), encoding="utf-8")
        html_to_pdf(html_path, pdf_path)
        pages2, n2 = find_pages(pdf_path, doc)
    return pages2, n2

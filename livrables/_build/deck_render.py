"""Moteur de diapositives : un modele (elements positionnes en pouces) -> PPTX (python-pptx, formes/tableaux/graphiques natifs)
et HTML -> PDF (jumeau fidele, les graphiques natifs y sont remplaces par leur image de repli)."""
from pathlib import Path
from html import escape
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image
from docmodel import runs, inline_html
from render_html import img_path, html_to_pdf

NUIT, PETROLE, VERT, TURQ, SOLEIL, ROUGE, GRIS, BLANC, INK, MUTED = "#0B1220", "#0F4C5C", "#10B981", "#06B6D4", "#FBBF24", "#EF4444", "#F1F5F9", "#FFFFFF", "#0F172A", "#64748B"
W, H = 13.333, 7.5
FONT = "Calibri"


def rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ----------------------------------------------------------------------------- constructeurs d'elements
def txt(x, y, w, h, text, size=14, bold=False, color=INK, align="l", valign="t", bullets=False, lh=1.12, italic=False):
    return dict(k="txt", x=x, y=y, w=w, h=h, text=text if isinstance(text, list) else [text], size=size, bold=bold, color=color, align=align, valign=valign, bullets=bullets, lh=lh, italic=italic)


def rect(x, y, w, h, fill=GRIS, line=None, r=0.08, lw=1.0):
    return dict(k="rect", x=x, y=y, w=w, h=h, fill=fill, line=line, r=r, lw=lw)


def img(x, y, w, h, path):
    return dict(k="img", x=x, y=y, w=w, h=h, path=path)


def kpi_fs(e):
    import re
    base = 30 if e['h'] >= 1.2 else 24
    n = len(re.sub(r'[*^_{}`]', '', e['value']))
    fit = (e['w'] - 0.4) * 72 / (0.52 * max(n, 1))
    return max(14, min(base, fit))


def kpi(x, y, w, h, value, label, color=PETROLE, sub=None):
    return dict(k="kpi", x=x, y=y, w=w, h=h, value=value, label=label, color=color, sub=sub)


def table(x, y, w, rows, colw, size=11, rowh=0.34, hl=(), align=None):
    return dict(k="table", x=x, y=y, w=w, rows=rows, colw=colw, size=size, rowh=rowh, hl=set(hl), align=align)


def chart(x, y, w, h, kind, cats, series, fallback, numfmt="0.0", legend=True, title=None, ytitle=None):
    return dict(k="chart", x=x, y=y, w=w, h=h, kind=kind, cats=cats, series=series, fallback=fallback, numfmt=numfmt, legend=legend, title=title, ytitle=ytitle)


def line(x1, y1, x2, y2, color=PETROLE, lw=1.5):
    return dict(k="line", x=x1, y=y1, w=x2 - x1, h=y2 - y1, color=color, lw=lw)


def slide(title, els, kicker="", notes="", bg="light", src=None):
    return dict(title=title, els=els, kicker=kicker, notes=notes, bg=bg, src=src)


# ----------------------------------------------------------------------------- PPTX
def _set_runs(par, text, size, bold, color, italic=False):
    for t, s in runs(text):
        r = par.add_run()
        r.text = t
        f = r.font
        st = s.split("+")
        f.name, f.size, f.bold, f.italic = FONT, Pt(size), bold or "b" in st, italic or "i" in st
        f.color.rgb = rgb(color)
        if "sup" in st:
            r._r.get_or_add_rPr().set("baseline", "30000")
        elif "sub" in st:
            r._r.get_or_add_rPr().set("baseline", "-25000")


def _textbox(sl, e):
    tb = sl.shapes.add_textbox(Inches(e["x"]), Inches(e["y"]), Inches(e["w"]), Inches(e["h"]))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[e["valign"]]
    for i, p in enumerate(e["text"]):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[e["align"]]
        par.line_spacing = e["lh"]
        par.space_after = Pt(e["size"] * 0.35 if e["bullets"] else 2)
        if e["bullets"]:
            pPr = par._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.24))))
            pPr.set("indent", str(-int(Inches(0.24))))
            bu = etree.SubElement(pPr, qn("a:buChar"))
            bu.set("char", "•")
        _set_runs(par, p, e["size"], e["bold"], e["color"], e["italic"])
    return tb


def _rect(sl, e):
    shp = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if e["r"] > 0 else MSO_SHAPE.RECTANGLE, Inches(e["x"]), Inches(e["y"]), Inches(e["w"]), Inches(e["h"]))
    if e["r"] > 0:
        shp.adjustments[0] = min(0.5, e["r"] / max(0.01, min(e["w"], e["h"])))
    if e["fill"]:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(e["fill"])
    else:
        shp.fill.background()
    if e["line"]:
        shp.line.color.rgb = rgb(e["line"])
        shp.line.width = Pt(e["lw"])
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _img(sl, e):
    p = img_path(e["path"])
    with Image.open(p) as im:
        iw, ih = im.size
    bw, bh = e["w"], e["h"]
    sc = min(bw / iw, bh / ih)
    w, h = iw * sc, ih * sc
    sl.shapes.add_picture(str(p), Inches(e["x"] + (bw - w) / 2), Inches(e["y"] + (bh - h) / 2), Inches(w), Inches(h))


def _table(sl, e):
    rows, cw = e["rows"], e["colw"]
    nr, nc = len(rows), len(rows[0])
    gf = sl.shapes.add_table(nr, nc, Inches(e["x"]), Inches(e["y"]), Inches(e["w"]), Inches(e["rowh"] * nr))
    tbl = gf.table
    tot = sum(cw)
    for j, c in enumerate(cw):
        tbl.columns[j].width = Inches(e["w"] * c / tot)
    for i in range(nr):
        tbl.rows[i].height = Inches(e["rowh"])
        for j in range(nc):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            par = tf.paragraphs[0]
            al = (e["align"] or ["l"] * nc)[j]
            par.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[al]
            head = i == 0
            _set_runs(par, str(rows[i][j]), e["size"], head or i in e["hl"], BLANC if head else INK)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(PETROLE if head else ("#FEF3C7" if i in e["hl"] else (GRIS if i % 2 == 0 else BLANC)))
    tblPr = tbl._tbl.tblPr
    for a in ("bandRow", "firstRow"):
        tblPr.set(a, "0")


def _chart(sl, e):
    kinds = {"col": XL_CHART_TYPE.COLUMN_CLUSTERED, "stack": XL_CHART_TYPE.COLUMN_STACKED, "line": XL_CHART_TYPE.LINE_MARKERS, "barstack": XL_CHART_TYPE.BAR_STACKED}
    cd = CategoryChartData()
    cd.categories = e["cats"]
    for name, vals, col in e["series"]:
        cd.add_series(name, vals)
    gf = sl.shapes.add_chart(kinds[e["kind"]], Inches(e["x"]), Inches(e["y"]), Inches(e["w"]), Inches(e["h"]), cd)
    ch = gf.chart
    ch.font.size, ch.font.name = Pt(11), FONT
    ch.has_legend = e["legend"] and len(e["series"]) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
    if e["title"]:
        ch.has_title = True
        ch.chart_title.text_frame.text = e["title"]
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
    else:
        ch.has_title = False
    plot = ch.plots[0]
    if e["kind"] in ("col", "stack", "barstack"):
        plot.gap_width = 40
    if e["kind"] in ("stack", "barstack"):
        plot.overlap = 100
    for s, (name, vals, col) in zip(plot.series, e["series"]):
        if e["kind"] == "line":
            s.format.line.color.rgb = rgb(col)
            s.format.line.width = Pt(2.5)
            s.smooth = False
            s.marker.format.fill.solid()
            s.marker.format.fill.fore_color.rgb = rgb(col)
        else:
            s.format.fill.solid()
            s.format.fill.fore_color.rgb = rgb(col)
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = rgb("#E2E8F0")
    va.tick_labels.number_format = e["numfmt"]
    va.tick_labels.number_format_is_linked = False
    va.format.line.fill.background()
    if e["ytitle"]:
        va.has_title = True
        va.axis_title.text_frame.text = e["ytitle"]
        va.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(10)
    ca = ch.category_axis
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    ca.format.line.color.rgb = rgb("#94A3B8")


def render_pptx(slides, path, meta):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    prs.core_properties.title, prs.core_properties.author = meta["title"], meta.get("author", "")
    blank = prs.slide_layouts[6]
    n = len(slides)
    for i, s in enumerate(slides, 1):
        sl = prs.slides.add_slide(blank)
        dark = s["bg"] == "dark"
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = rgb(NUIT if dark else BLANC)
        els = list(s["els"])
        if not dark:
            els = [rect(0, 0, W, 0.09, VERT, r=0)] + els
        for e in ([] if dark else [txt(0.55, 0.28, 9, 0.3, s["kicker"].upper(), size=10.5, bold=True, color=TURQ)]) + ([txt(0.55, 0.55, 12.2, 1.0, s["title"], size=26, bold=True, color=NUIT, valign="t", lh=1.0)] if not dark else []):
            els.append(e)
        if not dark:
            els.append(txt(0.55, 7.08, 8, 0.3, meta["footer"], size=9, color=MUTED))
            els.append(txt(11.6, 7.08, 1.2, 0.3, f"{i} / {n}", size=9, color=MUTED, align="r"))
            if s["src"]:
                els.append(txt(0.55, 6.8, 12.2, 0.3, "Source : " + s["src"], size=8.5, color=MUTED))
        for e in els:
            {"txt": _textbox, "rect": _rect, "img": _img, "table": _table, "chart": _chart}.get(e["k"], lambda a, b: None)(sl, e)
            if e["k"] == "kpi":
                _rect(sl, rect(e["x"], e["y"], e["w"], e["h"], GRIS, r=0.1))
                _rect(sl, rect(e["x"], e["y"] + 0.12, 0.07, e["h"] - 0.24, e["color"], r=0))
                _textbox(sl, txt(e["x"] + 0.2, e["y"] + 0.08, e["w"] - 0.3, e["h"] * 0.5, e["value"], size=kpi_fs(e), bold=True, color=e["color"], valign="m"))
                _textbox(sl, txt(e["x"] + 0.2, e["y"] + e["h"] * 0.52, e["w"] - 0.3, e["h"] * 0.46, [e["label"]] + ([e["sub"]] if e["sub"] else []), size=11, color=INK))
            elif e["k"] == "line":
                c = sl.shapes.add_connector(1, Inches(e["x"]), Inches(e["y"]), Inches(e["x"] + e["w"]), Inches(e["y"] + e["h"]))
                c.line.color.rgb = rgb(e["color"])
                c.line.width = Pt(e["lw"])
        sl.notes_slide.notes_text_frame.text = s["notes"]
        # transition en fondu (ne necessite aucune extension) ; pas de Morph ni de Zoom
        trans = etree.fromstring('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>')
        sld = sl._element
        sld.insert(list(sld).index(sld.find(qn("p:clrMapOvr"))) + 1 if sld.find(qn("p:clrMapOvr")) is not None else len(sld), trans)
    prs.save(str(path))


# ----------------------------------------------------------------------------- HTML jumeau
def _style(e, extra=""):
    return f"left:{e['x']}in;top:{e['y']}in;width:{e['w']}in;height:{e['h']}in;{extra}"


def render_html_deck(slides, meta):
    css = f"""@page {{ size: {W}in {H}in; margin: 0 }} * {{ box-sizing: border-box }} body {{ margin: 0; font-family: Calibri, 'Segoe UI', sans-serif; color: {INK} }}
.sl {{ position: relative; width: {W}in; height: {H}in; overflow: hidden; page-break-after: always; break-after: page }}
.sl > * {{ position: absolute }} .t {{ line-height: 1.12; overflow: hidden }} .t p {{ margin: 0 0 2pt 0 }} .t.b p {{ padding-left: .24in; text-indent: -.24in; margin-bottom: 4pt }}
.kpi {{ background: {GRIS}; border-radius: .1in }} .kpi i {{ position: absolute; left: 0; top: .12in; bottom: .12in; width: .07in }}
table {{ border-collapse: collapse; position: absolute }} td, th {{ padding: 0 .06in; vertical-align: middle; line-height: 1.1 }} th {{ background: {PETROLE}; color: #fff; text-align: left }}
img {{ object-fit: contain }}"""
    out = [f"<!doctype html><html lang='fr'><head><meta charset='utf-8'><title>{escape(meta['title'])}</title><style>{css}</style></head><body>"]
    n = len(slides)
    for i, s in enumerate(slides, 1):
        dark = s["bg"] == "dark"
        els = list(s["els"])
        if not dark:
            els = [rect(0, 0, W, 0.09, VERT, r=0), txt(0.55, 0.28, 9, 0.3, s["kicker"].upper(), size=10.5, bold=True, color=TURQ)] + els + \
                  [txt(0.55, 0.55, 12.2, 1.0, s["title"], size=26, bold=True, color=NUIT, lh=1.0), txt(0.55, 7.08, 8, 0.3, meta["footer"], size=9, color=MUTED), txt(11.6, 7.08, 1.2, 0.3, f"{i} / {n}", size=9, color=MUTED, align="r")]
            if s["src"]:
                els.append(txt(0.55, 6.8, 12.2, 0.3, "Source : " + s["src"], size=8.5, color=MUTED))
        out.append(f"<section class='sl' style='background:{NUIT if dark else BLANC}'>")
        for e in els:
            k = e["k"]
            if k == "txt":
                al = {"l": "left", "c": "center", "r": "right"}[e["align"]]
                jv = {"t": "flex-start", "m": "center", "b": "flex-end"}[e["valign"]]
                body = "".join(f"<p>{('• ' if e['bullets'] else '')}{inline_html(p)}</p>" for p in e["text"])
                out.append(f"<div class='t {'b' if e['bullets'] else ''}' style='{_style(e)}font-size:{e['size']}pt;font-weight:{700 if e['bold'] else 400};color:{e['color']};text-align:{al};display:flex;flex-direction:column;justify-content:{jv};line-height:{e['lh']};{'font-style:italic;' if e['italic'] else ''}padding:0 .04in'>{body}</div>")
            elif k == "rect":
                out.append(f"<div style='{_style(e)}background:{e['fill'] or 'transparent'};border-radius:{e['r']}in;{('border:%spt solid %s;' % (e['lw'], e['line'])) if e['line'] else ''}'></div>")
            elif k == "img":
                out.append(f"<img src='file:///{img_path(e['path']).as_posix()}' style='{_style(e)}'>")
            elif k == "chart":
                out.append(f"<img src='file:///{img_path(e['fallback']).as_posix()}' style='{_style(e)}'>")
            elif k == "kpi":
                sub = f"<div style='font-size:11pt'>{inline_html(e['sub'])}</div>" if e["sub"] else ""
                out.append(f"<div class='kpi' style='{_style(e)}'><i style='background:{e['color']}'></i><div style='position:absolute;left:.2in;top:.08in;right:.1in;height:{e['h'] * 0.5}in;display:flex;align-items:center;font-size:{kpi_fs(e)}pt;font-weight:700;color:{e['color']}'>{inline_html(e['value'])}</div>"
                           f"<div style='position:absolute;left:.2in;right:.1in;top:{e['h'] * 0.52}in;font-size:11pt;line-height:1.12'>{inline_html(e['label'])}{sub}</div></div>")
            elif k == "table":
                tot = sum(e["colw"])
                al = e["align"] or ["l"] * len(e["colw"])
                trs = []
                for ri, row in enumerate(e["rows"]):
                    cells = "".join(f"<{'th' if ri == 0 else 'td'} style='width:{e['w'] * e['colw'][j] / tot}in;text-align:{ {'l': 'left', 'c': 'center', 'r': 'right'}[al[j]] };font-size:{e['size']}pt;{'font-weight:700;' if ri in e['hl'] else ''}'>{inline_html(str(c))}</{'th' if ri == 0 else 'td'}>" for j, c in enumerate(row))
                    bg = "#FEF3C7" if ri in e["hl"] else (GRIS if ri % 2 == 0 else BLANC)
                    trs.append(f"<tr style='height:{e['rowh']}in;{'' if ri == 0 else 'background:' + bg}'>{cells}</tr>")
                out.append(f"<table style='left:{e['x']}in;top:{e['y']}in;width:{e['w']}in'>{''.join(trs)}</table>")
            elif k == "line":
                out.append(f"<div style='{_style(e)}border-top:{e['lw']}pt solid {e['color']}'></div>")
        out.append("</section>")
    return "".join(out) + "</body></html>"


def render_deck_pdf(slides, meta, html_path, pdf_path):
    Path(html_path).write_text(render_html_deck(slides, meta), encoding="utf-8")
    html_to_pdf(html_path, pdf_path)

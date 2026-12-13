"""Rendu d'un Doc en DOCX (python-docx) : styles de titres numerotes automatiquement, champs TOC / SEQ / PAGE,
equations OMML natives, tableaux et encadres. Le contenu vient du meme modele que le PDF."""
import re
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor, Emu
from docmodel import *
from render_html import img_path

PET, NUIT, VERT, GRISC = RGBColor(0x0F, 0x4C, 0x5C), RGBColor(0x0B, 0x12, 0x20), RGBColor(0x10, 0xB9, 0x81), RGBColor(0x64, 0x74, 0x8B)
CW = 17.4          # largeur utile en cm (marges de 1,8 cm)


TCPR = ["tcW", "gridSpan", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"]
TBLPR = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
TRPR = ["cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter", "cantSplit", "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden"]


def ordered_insert(parent, child, order):
    """Insere child dans parent a la position imposee par le schema OOXML (Word est strict sur l'ordre)."""
    tag = child.tag.split("}")[1]
    for old in parent.findall(qn("w:" + tag)):
        parent.remove(old)
    idx = order.index(tag)
    for sib in list(parent):
        st = sib.tag.split("}")[1]
        if st in order and order.index(st) > idx:
            sib.addprevious(child)
            return
    parent.append(child)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    ordered_insert(tcPr, shd, TCPR)


def cell_borders(cell, **kw):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        spec = kw.get(edge)
        e = OxmlElement(f"w:{edge}")
        if spec:
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(spec[0]))
            e.set(qn("w:color"), spec[1])
        else:
            e.set(qn("w:val"), "nil")
        b.append(e)
    ordered_insert(tcPr, b, TCPR)


def add_runs(par, text, size=None, color=None, bold=None):
    for t, s in runs(text):
        r = par.add_run(t)
        st = s.split("+")
        if "b" in st:
            r.bold = True
        if "i" in st:
            r.italic = True
        if "sup" in st:
            r.font.superscript = True
        if "sub" in st:
            r.font.subscript = True
        if "code" in st:
            r.font.name = "Consolas"
            r.font.size = Pt((size or 10.5) - 1)
        s = "code" if "code" in st else ""
        if size and s != "code":
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color
        if bold:
            r.bold = True


def field(par, instr, result=""):
    """Champ Word complexe (TOC, SEQ, PAGE...) avec un resultat provisoire."""
    def fc(kind):
        r = par.add_run()
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kind)
        r._r.append(e)
        return r
    fc("begin")
    r = par.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r._r.append(it)
    fc("separate")
    par.add_run(result)
    fc("end")


def setup(doc_title):
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.8)
    s.top_margin, s.bottom_margin = Cm(2.2), Cm(2.0)
    s.different_first_page_header_footer = True
    st = d.styles
    n = st["Normal"]
    n.font.name = "Calibri"
    n.font.size = Pt(10.5)
    n.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    n.paragraph_format.space_after = Pt(6)
    n.paragraph_format.line_spacing = 1.12
    for lvl, (sz, before, after) in {1: (22, 0, 12), 2: (14.5, 16, 6), 3: (11.5, 10, 4)}.items():
        h = st[f"Heading {lvl}"]
        h.font.name = "Calibri"
        h.font.size = Pt(sz)
        h.font.bold = True
        h.font.color.rgb = PET if lvl < 3 else RGBColor(0x1E, 0x29, 0x3B)
        h.element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        h.element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(before), Pt(after)
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.page_break_before = (lvl == 1)
    # titre non numerote (pages preliminaires, annexes)
    nn = st.add_style("Titre non numéroté", WD_STYLE_TYPE.PARAGRAPH)
    nn.base_style = st["Heading 1"]
    nn.paragraph_format.page_break_before = True
    npr = nn.element.get_or_add_pPr().get_or_add_numPr()
    npr.get_or_add_ilvl().val = 0
    npr.get_or_add_numId().val = 0
    cap = st["Caption"]
    cap.font.name = "Calibri"
    cap.font.size = Pt(9.2)
    cap.font.bold = True
    cap.font.italic = False
    cap.font.color.rgb = PET
    cap.paragraph_format.space_before, cap.paragraph_format.space_after = Pt(8), Pt(3)
    cap.paragraph_format.keep_with_next = True
    # numerotation automatique des titres (liste a plusieurs niveaux liee aux styles Heading 1-3)
    numbering = d.part.numbering_part.element
    absn = parse_xml(
        f'<w:abstractNum {nsdecls("w")} w:abstractNumId="90"><w:multiLevelType w:val="multilevel"/>'
        '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading1"/><w:suff w:val="space"/><w:lvlText w:val="Chapitre %1 —"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:lvl>'
        '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading2"/><w:suff w:val="space"/><w:lvlText w:val="%1.%2"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:lvl>'
        '<w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading3"/><w:suff w:val="space"/><w:lvlText w:val="%1.%2.%3"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:lvl>'
        "</w:abstractNum>")
    numbering.insert(0, absn)
    numbering.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="90"><w:abstractNumId w:val="90"/></w:num>'))
    for lvl in (1, 2, 3):
        npr = st[f"Heading {lvl}"].element.get_or_add_pPr().get_or_add_numPr()
        npr.get_or_add_ilvl().val = lvl - 1
        npr.get_or_add_numId().val = 90
    # mise a jour des champs a l'ouverture (table des matieres, listes, numeros)
    settings = d.settings.element
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    settings.append(upd)
    d.core_properties.title = doc_title
    d.core_properties.language = "fr-FR"
    return d


def header_footer(d, text):
    s = d.sections[0]
    hp = s.header.paragraphs[0]
    hp.text = ""
    r = hp.add_run(text)
    r.font.size, r.font.color.rgb = Pt(8), GRISC
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp = s.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for t, f in (("Page ", None), (None, "PAGE"), (" / ", None), (None, "NUMPAGES")):
        if t:
            r = fp.add_run(t)
            r.font.size, r.font.color.rgb = Pt(8.5), GRISC
        else:
            field(fp, f, "1")
            for rr in fp.runs[-5:]:
                rr.font.size, rr.font.color.rgb = Pt(8.5), GRISC


def cover(d, doc):
    m = doc.meta
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    shade(c, "0B2B38")
    c.width = Cm(CW)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(int(Cm(21.5).twips)))
    h.set(qn("w:hRule"), "atLeast")
    ordered_insert(trPr, h, TRPR)
    c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = c.paragraphs[0]
    r = p.add_run(m.get("tag", "").upper())
    r.font.size, r.font.color.rgb, r.bold = Pt(10.5), RGBColor(0xFB, 0xBF, 0x24), True
    p.paragraph_format.space_after = Pt(18)
    p = c.add_paragraph()
    r = p.add_run(doc.title)
    r.font.size, r.font.color.rgb, r.bold = Pt(30), RGBColor(0xFF, 0xFF, 0xFF), True
    p.paragraph_format.space_after = Pt(10)
    p = c.add_paragraph()
    r = p.add_run("▬▬▬")
    r.font.size, r.font.color.rgb = Pt(14), VERT
    p = c.add_paragraph()
    r = p.add_run(doc.subtitle)
    r.font.size, r.font.color.rgb = Pt(14), RGBColor(0xCB, 0xD5, 0xE1)
    p.paragraph_format.space_after = Pt(16)
    for k, v in m.get("lines", []):
        p = c.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(k + "  ")
        r.font.size, r.font.color.rgb, r.bold = Pt(10.5), RGBColor(0xFB, 0xBF, 0x24), True
        r = p.add_run(v)
        r.font.size, r.font.color.rgb = Pt(10.5), RGBColor(0xE2, 0xE8, 0xF0)
    for ce in (c,):
        cell_borders(ce)


def picture(d, path, width_cm, alt, max_h=19.0):
    from PIL import Image as _I
    with _I.open(path) as _im:
        asp = _im.height / _im.width
    if width_cm * asp > max_h:                 # image haute : on plafonne la hauteur pour ne pas la scinder entre deux pages
        width_cm = max_h / asp
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    pic = run.add_picture(str(path), width=Cm(width_cm))
    pic._inline.docPr.set("descr", alt)
    pic._inline.docPr.set("title", alt[:60])
    return p


def caption(d, label, n, text):
    p = d.add_paragraph(style="Caption")
    p.add_run(f"{label} ")
    field(p, f"SEQ {label} \\* ARABIC", str(n))
    p.add_run(f" — {text}")
    return p


def table(d, b):
    hdr, rows = b["header"], b["rows"]
    nc = len(hdr)
    al = b["align"] or ["l"] * nc
    sz = 7.6 if b["small"] else 8.8
    if b["caption"]:
        cp = caption(d, "Tableau", b["n"], re.sub(r"[*^_{}`]", "", b["caption"]))
    t = d.add_table(rows=1 + len(rows), cols=nc)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    ws = b["widths"] or [100 / nc] * nc
    tblPr = t._tbl.tblPr
    ordered_insert(tblPr, parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'), TBLPR)
    for ri, row in enumerate([hdr] + rows):
        tr = t.rows[ri]
        trPr = tr._tr.get_or_add_trPr()
        ordered_insert(trPr, OxmlElement("w:cantSplit"), TRPR)
        if ri == 0:
            ordered_insert(trPr, OxmlElement("w:tblHeader"), TRPR)
        for ci, val in enumerate(row):
            c = tr.cells[ci]
            c.width = Cm(CW * ws[ci] / 100)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP if ri else WD_CELL_VERTICAL_ALIGNMENT.BOTTOM
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = {"r": WD_ALIGN_PARAGRAPH.RIGHT, "c": WD_ALIGN_PARAGRAPH.CENTER}.get(al[ci], WD_ALIGN_PARAGRAPH.LEFT)
            if ri == 0:
                shade(c, "0F4C5C")
                add_runs(p, str(val), size=sz, color=RGBColor(255, 255, 255), bold=True)
            else:
                hl = (ri - 1) in b["hl"] or (b["bold_last"] and ri == len(rows))
                if hl:
                    shade(c, "FEF3C7")
                elif ri % 2 == 0:
                    shade(c, "F8FAFC")
                add_runs(p, str(val), size=sz, bold=hl)
            cell_borders(c, bottom=(4, "CBD5E1"))
    if b["note"]:
        p = d.add_paragraph()
        add_runs(p, b["note"], size=8, color=GRISC)
    else:
        d.add_paragraph().paragraph_format.space_after = Pt(2)


def box(d, b):
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    c.width = Cm(CW)
    fill, edge = {"info": ("ECFEFF", "06B6D4"), "warn": ("FFFBEB", "F59E0B"), "bad": ("FEF2F2", "EF4444")}.get(b["kind"], ("F0FDF4", "10B981"))
    shade(c, fill)
    cell_borders(c, left=(24, edge))
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    add_runs(p, b["title"], size=10, color=PET, bold=True)
    p2 = c.add_paragraph()
    p2.paragraph_format.space_after = Pt(2)
    add_runs(p2, b["text"], size=9.6)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


def list_items(d, items, ordered):
    for i, it in enumerate(items, 1):
        p = d.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent, pf.first_line_indent, pf.space_after = Cm(0.9), Cm(-0.5), Pt(2.5)
        pf.tab_stops.add_tab_stop(Cm(0.9))
        p.add_run(("%d." % i if ordered else "•") + "\t")
        add_runs(p, it)


def auto_list(d, entries, instr):
    """Champ de liste (TOC \\o ... / TOC \\c) dont le resultat provisoire enumere les entrees : Word le met a jour a l'ouverture."""
    first = True
    for i, (txt, ind) in enumerate(entries):
        p = d.add_paragraph()
        p.paragraph_format.left_indent = Cm(ind)
        p.paragraph_format.space_after = Pt(1.5)
        if first:
            r = p.add_run()
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "begin"); r._r.append(e)
            r = p.add_run()
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; r._r.append(it)
            r = p.add_run()
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "separate"); r._r.append(e)
            first = False
        add_runs(p, txt, size=10)
        if i == len(entries) - 1:
            r = p.add_run()
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r._r.append(e)


def render_docx(doc, path):
    d = setup(doc.title)
    header_footer(d, "Montage financier et viabilité d’un projet photovoltaïque")
    cover(d, doc)
    clean = lambda s: re.sub(r"[*^_{}`]", "", s)
    first_block = True
    for b in doc.blocks:
        t = b["t"]
        if t == "h":
            style = f"Heading {b['level']}" if b["numbered"] else "Titre non numéroté"
            if not b["numbered"] and b["level"] > 1:
                style = f"Heading {b['level']}"
            p = d.add_paragraph(style=style)
            if b["level"] == 1 and first_block and False:
                pass
            lab = "" if b["numbered"] else (b["num"] + " " if b["num"] else "")
            add_runs(p, lab + b["text"])
            if not b["newpage"] and b["level"] == 1:
                p.paragraph_format.page_break_before = False
            if not b["numbered"] and b["level"] > 1:
                npr = p._p.get_or_add_pPr().get_or_add_numPr()
                npr.get_or_add_ilvl().val = 0
                npr.get_or_add_numId().val = 0
        elif t == "p":
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_runs(p, b["text"])
        elif t in ("ul", "ol"):
            list_items(d, b["items"], t == "ol")
        elif t == "table":
            table(d, b)
        elif t == "fig":
            f = b["f"]
            picture(d, img_path(f["png"]), CW * b["width"], f["titre"])
            cp = caption(d, "Figure", b["n"], f["titre"])
            cp.paragraph_format.keep_with_next = False
            p = d.add_paragraph()
            p.paragraph_format.space_after = Pt(8)
            add_runs(p, f["legende"], size=8.8)
            add_runs(p, f"  Source : {f['source']}.", size=7.8, color=GRISC)
        elif t == "shot":
            s = b["s"]
            picture(d, img_path(s["dossier"] + "/" + s["fichier"]), CW * 0.92, s["titre"], max_h=14.5)
            cp = caption(d, "Figure", b["n"], f"Capture : {s['titre']}")
            cp.paragraph_format.keep_with_next = True
            p = d.add_paragraph()
            p.paragraph_format.space_after = Pt(3)
            add_runs(p, f"{s['legende']} {s['description']}", size=8.8)
            add_runs(p, "  Source : capture de l’application (dist/site.html), 13/12/2026.", size=7.8, color=GRISC)
            pr = [f"{k.replace('_', ' ')} : {v}" for k, v in s["parametres"].items() if v not in (None, 0) or k in ("choc_production_pct", "choc_tarif_pct")]
            rs = (s.get("indicateurs_affiches") or [])[:6] or [s.get("statistiques_affichees", "—")]
            tb = d.add_table(rows=1, cols=2)
            tb.alignment = WD_TABLE_ALIGNMENT.CENTER
            for c, (ttl, items) in zip(tb.rows[0].cells, (("Paramètres utilisés", pr), ("Résultats affichés", rs))):
                c.width = Cm(CW / 2)
                shade(c, "F8FAFC")
                cell_borders(c, top=(4, "CBD5E1"), bottom=(4, "CBD5E1"), left=(4, "CBD5E1"), right=(4, "CBD5E1"))
                pp = c.paragraphs[0]
                pp.paragraph_format.space_after = Pt(1)
                add_runs(pp, ttl, size=8.3, bold=True)
                for it in items:
                    q = c.add_paragraph()
                    q.paragraph_format.space_after = Pt(0)
                    q.paragraph_format.line_spacing = 1.0
                    add_runs(q, it, size=8)
            p = d.add_paragraph()
            p.paragraph_format.space_after = Pt(8)
            add_runs(p, "**Interprétation financière.** " + b["interp"], size=8.8)
        elif t == "eq":
            p = d.add_paragraph()
            pf = p.paragraph_format
            pf.tab_stops.add_tab_stop(Cm(CW / 2), WD_TAB_STOP_ALIGN("center"))
            pf.tab_stops.add_tab_stop(Cm(CW), WD_TAB_STOP_ALIGN("right"))
            p.add_run("\t")
            p._p.append(parse_xml(f'<m:oMath xmlns:m="{M_NS}">{omml(b["math"])}</m:oMath>'))
            p.add_run(f"\t({b['n']})")
        elif t == "box":
            box(d, b)
        elif t == "pb":
            d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        elif t == "toc":
            p = d.add_paragraph(style="Titre non numéroté")
            p.add_run("Table des matières")
            auto_list(d, [((h["num"] + " " if h["num"] else "") + clean(h["text"]), 0 if h["level"] == 1 else 0.6) for h in doc.headings(2)], 'TOC \\o "1-2" \\h \\z \\u')
        elif t == "lof":
            p = d.add_paragraph(style="Titre non numéroté")
            p.add_run("Liste des figures")
            auto_list(d, [(f"Figure {x['n']} — " + (x["f"]["titre"] if x["t"] == "fig" else "Capture : " + x["s"]["titre"]), 0) for x in doc.blocks if x["t"] in ("fig", "shot")],
                      'TOC \\h \\z \\c "Figure"')
        elif t == "lot":
            p = d.add_paragraph(style="Titre non numéroté")
            p.add_run("Liste des tableaux")
            auto_list(d, [(f"Tableau {x['n']} — {clean(x['caption'])}", 0) for x in doc.blocks if x["t"] == "table" and x["caption"]], 'TOC \\h \\z \\c "Tableau"')
        first_block = False
    d.save(str(path))


def WD_TAB_STOP_ALIGN(kind):
    return {"center": WD_TAB_ALIGNMENT.CENTER, "right": WD_TAB_ALIGNMENT.RIGHT}[kind]

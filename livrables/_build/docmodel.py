"""Modele de document unique, rendu en DOCX (render_docx) et en HTML/PDF (render_html).
Le contenu est ecrit une seule fois : les deux formats ne peuvent pas diverger."""
import re
from html import escape

# ---------------------------------------------------------------------------- inline : **gras** *italique* ^{exp} _{ind} `code`
_TOK = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|\^\{.+?\}|_\{.+?\}|`.+?`)")


def runs(text):
    """Retourne une liste de (texte, style) avec style dans {'', 'b', 'i', 'sup', 'sub', 'code'}."""
    out = []
    for part in _TOK.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            for t, s in runs(part[2:-2]):          # exposants et indices a l'interieur du gras
                out.append((t, "+".join(x for x in ("b", s) if x)))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            for t, s in runs(part[1:-1]):
                out.append((t, "+".join(x for x in ("i", s) if x)))
        elif part.startswith("^{"):
            out.append((part[2:-1], "sup"))
        elif part.startswith("_{"):
            out.append((part[2:-1], "sub"))
        elif part.startswith("`"):
            out.append((part[1:-1], "code"))
        else:
            out.append((part, ""))
    return out


def inline_html(text):
    h = []
    for t, s in runs(text):
        t = escape(t)
        for st in s.split("+"):
            t = {"b": f"<b>{t}</b>", "i": f"<i>{t}</i>", "sup": f"<sup>{t}</sup>", "sub": f"<sub>{t}</sub>", "code": f"<code>{t}</code>"}.get(st, t)
        h.append(t)
    return "".join(h)


# ---------------------------------------------------------------------------- mathematiques : arbres -> MathML et OMML
# noeuds : ("t", "texte droit") ("v", "variable italique") ("sub", base, ind) ("sup", base, exp) ("frac", num, den)
#          ("sum", bas, haut, corps) ("par", corps) ("row", [noeuds])
def T(s): return ("t", s)
def V(s): return ("v", s)
def SUB(b, s): return ("sub", b, s)
def SUP(b, s): return ("sup", b, s)
def FRAC(n, d): return ("frac", n, d)
def SUM(lo, hi, body): return ("sum", lo, hi, body)
def PAR(b): return ("par", b)
def ROW(*xs): return ("row", list(xs))


def mathml(n):
    k = n[0]
    if k == "t":
        return f"<mtext>{escape(n[1])}</mtext>" if len(n[1]) > 1 and n[1].replace(" ", "").isalpha() else f"<mo>{escape(n[1])}</mo>" if not n[1].replace(".", "").replace(",", "").isalnum() else f"<mn>{escape(n[1])}</mn>"
    if k == "v":
        return f"<mi>{escape(n[1])}</mi>"
    if k == "sub":
        return f"<msub>{mathml(n[1])}{mathml(n[2])}</msub>"
    if k == "sup":
        return f"<msup>{mathml(n[1])}{mathml(n[2])}</msup>"
    if k == "frac":
        return f"<mfrac><mrow>{mathml(n[1])}</mrow><mrow>{mathml(n[2])}</mrow></mfrac>"
    if k == "sum":
        return f"<mrow><munderover><mo>∑</mo><mrow>{mathml(n[1])}</mrow><mrow>{mathml(n[2])}</mrow></munderover>{mathml(n[3])}</mrow>"
    if k == "par":
        return f"<mrow><mo>(</mo>{mathml(n[1])}<mo>)</mo></mrow>"
    if k == "row":
        return "<mrow>" + "".join(mathml(x) for x in n[1]) + "</mrow>"
    raise ValueError(k)


M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def omml(n):
    k = n[0]
    if k == "t":
        return f'<m:r><m:rPr><m:sty m:val="p"/></m:rPr><m:t xml:space="preserve">{escape(n[1])}</m:t></m:r>'
    if k == "v":
        return f"<m:r><m:t>{escape(n[1])}</m:t></m:r>"
    if k == "sub":
        return f"<m:sSub><m:e>{omml(n[1])}</m:e><m:sub>{omml(n[2])}</m:sub></m:sSub>"
    if k == "sup":
        return f"<m:sSup><m:e>{omml(n[1])}</m:e><m:sup>{omml(n[2])}</m:sup></m:sSup>"
    if k == "frac":
        return f"<m:f><m:num>{omml(n[1])}</m:num><m:den>{omml(n[2])}</m:den></m:f>"
    if k == "sum":
        return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr><m:sub>{omml(n[1])}</m:sub><m:sup>{omml(n[2])}</m:sup>'
                f"<m:e>{omml(n[3])}</m:e></m:nary>")
    if k == "par":
        return f"<m:d><m:e>{omml(n[1])}</m:e></m:d>"
    if k == "row":
        return "".join(omml(x) for x in n[1])
    raise ValueError(k)


# ---------------------------------------------------------------------------- document
class Doc:
    def __init__(self, title, subtitle, meta=None):
        self.title, self.subtitle, self.meta = title, subtitle, meta or {}
        self.blocks = []
        self._c = [0, 0, 0]
        self.nfig = self.ntab = self.neq = 0

    # titres : level 1 = chapitre (numerote), 2 et 3 = sections ; numbered=False pour les pages preliminaires et annexes
    def h(self, level, text, numbered=True, label=None, newpage=None):
        if numbered:
            self._c[level - 1] += 1
            for j in range(level, 3):
                self._c[j] = 0
            num = ".".join(str(x) for x in self._c[:level])
            lab = f"Chapitre {num} —" if level == 1 else num
        else:
            lab = label or ""
        b = dict(t="h", level=level, text=text, num=lab, numbered=numbered, newpage=(level == 1) if newpage is None else newpage)
        self.blocks.append(b)
        return b

    def p(self, text, cls=""):
        self.blocks.append(dict(t="p", text=text, cls=cls))

    def ul(self, items):
        self.blocks.append(dict(t="ul", items=items))

    def ol(self, items):
        self.blocks.append(dict(t="ol", items=items))

    def table(self, header, rows, caption=None, widths=None, align=None, note=None, small=False, bold_last=False, hl_rows=()):
        if caption:
            self.ntab += 1
        self.blocks.append(dict(t="table", header=header, rows=rows, caption=caption, widths=widths, align=align, note=note, small=small,
                                n=self.ntab if caption else None, bold_last=bold_last, hl=set(hl_rows)))

    def fig(self, f, width=1.0, with_legend=True):
        """f : entree du registre figures.json."""
        self.nfig += 1
        self.blocks.append(dict(t="fig", f=f, width=width, n=self.nfig, with_legend=with_legend))

    def shot(self, spec, interp):
        self.nfig += 1
        self.blocks.append(dict(t="shot", s=spec, interp=interp, n=self.nfig))

    def eq(self, math, text_after=None):
        self.neq += 1
        self.blocks.append(dict(t="eq", math=math, n=self.neq))

    def box(self, title, text, kind="info"):
        self.blocks.append(dict(t="box", title=title, text=text, kind=kind))

    def pb(self):
        self.blocks.append(dict(t="pb"))

    def toc(self):
        self.blocks.append(dict(t="toc"))

    def lof(self):
        self.blocks.append(dict(t="lof"))

    def lot(self):
        self.blocks.append(dict(t="lot"))

    def raw(self, kind, **kw):
        self.blocks.append(dict(t=kind, **kw))

    # utilitaires pour les listes automatiques
    def headings(self, maxlevel=2):
        return [b for b in self.blocks if b["t"] == "h" and b["level"] <= maxlevel]

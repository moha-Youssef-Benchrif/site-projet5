import json
from docmodel import *
from render_html import build_pdf
from render_docx import render_docx
figs = {f["id"]: f for f in json.load(open("out/figures.json", encoding="utf-8"))}
shots = json.load(open("../Photovoltaic_Project_Finance/04_Application_Screenshots/legendes_captures.json", encoding="utf-8"))
d = Doc("Titre de test", "Sous-titre de test", dict(tag="Test", lines=[("Auteur", "[à compléter]")]))
d.toc(); d.lof(); d.lot()
d.raw("marker")
d.h(1, "Premier chapitre", newpage=True)
d.h(2, "Une section")
d.p("Texte avec **gras**, *italique*, exposant 10^{3}, indice CF_{t} et `code`. Accents : é è ç œ — « guillemets ».")
d.ul(["Premier point", "Deuxième point avec **gras**"]); d.ol(["Un", "Deux"])
d.eq(ROW(T("VAN = "), SUM(ROW(V("t"), T("="), T("0")), V("N"), FRAC(SUB(V("CF"), V("t")), SUP(PAR(ROW(T("1+"), V("r"))), V("t"))))))
d.table(["Indicateur", "A", "B"], [["VAN", "7,75", "7,75"], ["DSCR", "1,22", "0,51"]], caption="Test de tableau", widths=[50, 25, 25], align=["l", "r", "r"], note="Note de bas de tableau.")
d.fig(figs["F08"])
d.shot(shots[0], "Interprétation de test.")
d.box("Titre de l’encadré", "Contenu de l’encadré avec **gras**.", "warn")
d.h(2, "Seconde section"); d.h(3, "Sous-section")
d.p("Fin.")
pages, n = build_pdf(d, "out/test.pdf", "out/test.html")
print("PDF", n, "pages ; pages des titres :", pages)
render_docx(d, "out/test.docx")
import docx
x = docx.Document("out/test.docx")
print("DOCX relu :", len(x.paragraphs), "paragraphes,", len(x.tables), "tableaux,", len(x.inline_shapes), "images")

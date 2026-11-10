#!/usr/bin/env python3
"""Assemble le site a partir de src/ et assets/.

Produit deux sorties :
  index.html        le site, liant assets/css et assets/js (developpement)
  dist/site.html    une version autonome en un seul fichier (partage, artefact)

Usage : python3 build.py
"""
import io, os, pathlib

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
CSS = ROOT / "assets" / "css" / "style.css"
JS_DIR = ROOT / "assets" / "js"

# L'ordre des fragments de corps, et celui des scripts, sont significatifs :
# 05-views.js appelle render() en dernier et a besoin des donnees des scripts precedents.
BODY = ["10-intro.html", "20-chaine.html", "30-dashboard.html", "40-risques.html",
        "50-soutenance.html", "60-guide.html", "70-methodologie.html", "80-diagnostic.html",
        "90-footer.html"]
# 06-diag.js ne participe pas a render() : il peut suivre 05-views.js.
SCRIPTS = ["01-data.js", "02-engine.js", "03-ui.js", "04-nav.js", "05-views.js", "06-diag.js"]
# Outils de developpement : charges dans index.html seulement, jamais dans dist/site.html.
DEV_SCRIPTS = ["dev-edit.js"]

TITLE = "Montage PV Tanger — Projet 5"
DESC = ("Financement d'une centrale photovoltaique industrielle en autoconsommation, "
        "region Tanger-Tetouan-Al Hoceima : modele horaire 12x24, trois montages "
        "compares par la methode APV, tableau de bord interactif.")
FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600"
         "&family=Inter:wght@400;500;600;700&display=swap")


def read(p):
    return io.open(p, encoding="utf-8").read()


def head(inline_css):
    css = ("<style>\n" + read(CSS) + "\n</style>") if inline_css \
        else '<link rel="stylesheet" href="assets/css/style.css">'
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta name="color-scheme" content="light dark">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
{css}
</head>
<body>
"""


def build(inline, out):
    parts = [head(inline)]
    parts += [read(SRC / f) for f in BODY]
    if inline:
        parts.append("\n<script>\n")
        parts += [read(JS_DIR / f) + "\n" for f in SCRIPTS]
        parts.append("</script>\n")
    else:
        parts += [f'<script src="assets/js/{f}"></script>\n' for f in SCRIPTS + DEV_SCRIPTS]
    parts.append("</body>\n</html>\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    io.open(out, "w", encoding="utf-8").write("".join(parts))
    return out.stat().st_size


if __name__ == "__main__":
    a = build(False, ROOT / "index.html")
    b = build(True, ROOT / "dist" / "site.html")
    print(f"index.html     {a/1024:7.1f} Ko  (assets lies)")
    print(f"dist/site.html {b/1024:7.1f} Ko  (autonome)")

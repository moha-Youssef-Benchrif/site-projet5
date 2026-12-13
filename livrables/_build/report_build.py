"""Assemble et genere le rapport : Word + PDF (meme modele de document)."""
import json
import shutil
import sys
from pathlib import Path
from docmodel import *
from render_html import build_pdf
from render_docx import render_docx
import rp_part1, rp_part2, rp_part3, rp_part4

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "Photovoltaic_Project_Finance" / "01_Rapport"
OUT.mkdir(parents=True, exist_ok=True)

d = Doc("Montage financier et analyse de la viabilité économique d’un projet photovoltaïque",
        "Modélisation financière, structuration du financement, évaluation de la rentabilité et digitalisation de l’aide à la décision",
        dict(tag="Projet 5 · Montage financier II · EMSI Tanger",
             lines=[("Réalisé par", "[noms des étudiants : à compléter]"), ("Encadrant", "[à compléter]"), ("Filière", "Génie financier, 5e année"),
                    ("Date de rédaction", "13 décembre 2026"), ("Cas d’étude", "Usine fictive à Tanger : aucune donnée d’entreprise réelle")]))
for part in (rp_part1, rp_part2, rp_part3, rp_part4):
    part.build(d)

name = "01_Rapport_Montage_Financier_Photovoltaique"
pages, n = build_pdf(d, OUT / f"{name}.pdf", HERE / "out" / "rapport.html")
render_docx(d, OUT / f"{name}.docx")
json.dump(dict(pages=n, figures=d.nfig, tableaux=d.ntab, equations=d.neq), open(HERE / "out" / "rapport_stats.json", "w"))
print(f"PDF : {n} pages ; {d.nfig} figures ; {d.ntab} tableaux ; {d.neq} équations")

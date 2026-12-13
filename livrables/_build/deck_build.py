"""Genere la presentation : PowerPoint (natif) + PDF (jumeau HTML)."""
from pathlib import Path
import json
from deck_render import *
import deck_content

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "Photovoltaic_Project_Finance" / "02_Presentation"
OUT.mkdir(parents=True, exist_ok=True)
meta = dict(title="Montage financier et analyse de la viabilité économique d’un projet photovoltaïque", author="[à compléter]",
            footer="Montage financier d’un projet photovoltaïque · EMSI Tanger · décembre 2026")
sl = deck_content.slides()
name = "02_Presentation_Montage_Financier_Photovoltaique"
render_pptx(sl, OUT / f"{name}.pptx", meta)
render_deck_pdf(sl, meta, HERE / "out" / "deck.html", OUT / f"{name}.pdf")
json.dump(dict(slides=len(sl)), open(HERE / "out" / "deck_stats.json", "w"))
print(len(sl), "diapositives")

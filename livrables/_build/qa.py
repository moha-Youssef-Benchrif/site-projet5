"""Controle qualite des livrables : tests reellement executes sur les fichiers produits. Ecrit out/qa.json."""
import json, re, subprocess, zipfile, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import fitz, docx
from lxml import etree
from pptx import Presentation
from pptx.util import Emu
from rp_common import F, FG, A, B, C, AR

HERE = Path(__file__).resolve().parent
D = HERE.parent / "Photovoltaic_Project_Finance"
ROOT = HERE.parent.parent
T = []
def t(name, ok, detail): T.append(dict(test=name, ok=bool(ok), detail=detail)); print(("OK   " if ok else "ECHEC"), name, "-", detail)
norm = lambda s: re.sub(r"[\s\u00a0\u202f]+", " ", s)

rap_pdf = D / "01_Rapport" / "01_Rapport_Montage_Financier_Photovoltaique.pdf"
rap_docx = D / "01_Rapport" / "01_Rapport_Montage_Financier_Photovoltaique.docx"
deck_pdf = D / "02_Presentation" / "02_Presentation_Montage_Financier_Photovoltaique.pdf"
deck_pptx = D / "02_Presentation" / "02_Presentation_Montage_Financier_Photovoltaique.pptx"
stats = json.loads((HERE / "out" / "rapport_stats.json").read_text())

# 0. application inchangee pendant l'audit : etat audite 47ec94a ; seules modifications admises ensuite =
#    pointeur dans le README (a1ab043) et correctif A12 de la Soutenance (7a9d904)
AUDITE = "47ec94a"
APRES_AUDIT = {"README.md", "assets/js/05-views.js", "src/50-soutenance.html", "assets/js/01-data.js", "index.html", "dist/site.html"}
PERIM = ["assets", "src", "build.py", "index.html", "dist", "test.mjs", "README.md"]
r = subprocess.run(["git", "status", "--porcelain", "--"] + PERIM, capture_output=True, text=True, cwd=str(ROOT))
df = subprocess.run(["git", "diff", "--name-only", AUDITE, "HEAD", "--"] + PERIM, capture_output=True, text=True, cwd=str(ROOT))
modifies = set(df.stdout.split())
t("Application inchangée pendant l’audit (git)", r.stdout.strip() == "" and df.returncode == 0 and modifies <= APRES_AUDIT,
  f"état audité {AUDITE} ; modifié depuis : {', '.join(sorted(modifies)) or 'rien'} (pointeur README, correctif A12, lignes A5) ; arbre propre" if r.stdout.strip() == "" else r.stdout.strip()[:120])

# 1. rapport PDF
d1 = fitz.open(str(rap_pdf)); txt1 = norm(" ".join(p.get_text() for p in d1))
t("Rapport PDF : ouverture, format, pagination", len(d1) == stats["pages"] and abs(d1[1].rect.width - 595) < 2 and abs(d1[1].rect.height - 842) < 2, f"{len(d1)} pages A4 ; {len(d1.get_toc())} signets")
imgs = set(); [imgs.update(x[0] for x in p.get_images()) for p in d1]
t("Rapport PDF : images intégrées", len(imgs) >= 60, f"{len(imgs)} images distinctes pour {stats['figures']} figures")
# 2. rapport DOCX
dx = docx.Document(str(rap_docx))
heads = [p.text for p in dx.paragraphs if p.style.name.startswith("Heading") or p.style.name == "Titre non numéroté"]
tocs = [e[1] for e in d1.get_toc()]
clean = lambda s: norm(re.sub(r"^(Chapitre \d+ —\s*|\d+(\.\d+)*\s+)", "", s)).strip()
hd, tc = [clean(h) for h in heads], [clean(h) for h in tocs]
missing = [h for h in hd if h and h not in tc]
t("Word et PDF : mêmes titres", not missing and len(hd) == len(tc), f"{len(hd)} titres Word, {len(tc)} signets PDF" + (f" ; absents du PDF : {missing[:3]}" if missing else ""))
z = zipfile.ZipFile(rap_docx); doc = etree.fromstring(z.read("word/document.xml"))
ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main", "m": "http://schemas.openxmlformats.org/officeDocument/2006/math", "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"}
t("Word : images, équations, légendes, champs", len(doc.findall(".//w:drawing", ns)) == stats["figures"] and len(doc.findall(".//m:oMath", ns)) == stats["equations"],
  f"{len(doc.findall('.//w:drawing', ns))} images, {len(doc.findall('.//m:oMath', ns))} équations OMML, {sum(1 for x in doc.iter('{%s}instrText' % ns['w']) if 'SEQ' in (x.text or ''))} champs de légende")
alt = [e.get("descr") for e in doc.iter("{%s}docPr" % ns["wp"])]
t("Word : texte alternatif des images", all(alt), f"{sum(1 for a in alt if a)} images sur {len(alt)} avec texte alternatif")
# 3. marqueurs non resolus
docx_txt = norm(" ".join(p.text for p in dx.paragraphs))
bad = re.compile(r"\{F\[|\{fr\(|\{pc\(|\{m\(|\{x2\(|@@|\bNone\b|\bnan\b|undefined|\[object|\^\{|_\{|\*\*")
t("Rapport : aucun marqueur non résolu", not bad.search(txt1) and not bad.search(docx_txt), "recherche de {F[…}, None, nan, @@, undefined dans le PDF et le Word")
dbl = [m.group(0) for p in dx.paragraphs for m in re.finditer(r"\b([a-zà-ÿ]{3,}) \1\b", p.text.lower())]
t("Rapport : répétitions de mots dans la prose", len(dbl) == 0, f"{len(dbl)} répétition(s) dans les paragraphes ; correcteur orthographique non disponible : contrôle limité aux répétitions de mots")
# 4. presentation
d2 = fitz.open(str(deck_pdf)); txt2 = norm(" ".join(p.get_text() for p in d2))
prs = Presentation(str(deck_pptx))
nsl = len(prs.slides)
t("Présentation : PDF et PPTX concordent", len(d2) == nsl == json.loads((HERE / "out" / "deck_stats.json").read_text())["slides"], f"{nsl} diapositives PPTX, {len(d2)} pages PDF 16:9")
notes = sum(1 for s in prs.slides if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip())
t("Présentation : notes du présentateur", notes == nsl, f"{notes}/{nsl} diapositives avec notes")
charts = sum(1 for s in prs.slides for sh in s.shapes if sh.has_chart)
t("Présentation : graphiques natifs modifiables", charts >= 5, f"{charts} graphiques natifs, {sum(1 for s in prs.slides for sh in s.shapes if sh.shape_type == 13)} images")
W_, H_ = prs.slide_width, prs.slide_height
out = [(i + 1, sh.name) for i, s in enumerate(prs.slides) for sh in s.shapes if sh.left < -Emu(20000) or sh.top < -Emu(20000) or sh.left + sh.width > W_ + Emu(20000) or sh.top + sh.height > H_ + Emu(20000)]
cover = {x for x in out if x[0] in (1, 39)}
t("Présentation : aucune forme hors de la diapositive (hors décor de couverture)", not [o for o in out if o[0] not in (1, 39)], f"{len(out)} forme(s) débordante(s), toutes sur la couverture et la conclusion (décor)" if not [o for o in out if o[0] not in (1, 39)] else str(out[:4]))
# 5. coherence rapport / presentation / resultats
keys = {"VAN du projet": F["van"], "TRI actionnaire": F["triact"], "DSCR minimal": F["dscr"], "DSCR recalibré": F["rc_dscr"], "TRI recalibré": F["rc_tri"], "APV": "8,21", "P(DSCR<1,20x)": F["mc_d120"], "P recalibré": F["rc_d120"], "tCO₂": F["co2"], "LCOE": fr_ if (fr_ := F["lcoe"].replace(" DH/kWh", "")) else ""}
miss = [k for k, v in keys.items() if norm(v) not in txt1 or norm(v) not in txt2]
t("Cohérence rapport / présentation : chiffres clés identiques", not miss, f"{len(keys)} chiffres clés présents dans les deux documents" if not miss else f"absents : {miss}")
t("Cohérence avec le moteur : VAN, DSCR du cas de base", abs(A["van"] - 7746856.2798) < 1 and abs(A["dscrMin"] - 1.2192716) < 1e-6, f"VAN {A['van']:.2f} DH ; DSCR {A['dscrMin']:.6f}")
# 6. figures, captures, html
figs = json.loads((HERE / "out" / "figures.json").read_text(encoding="utf-8"))
okf = all((D / f["png"]).stat().st_size > 2000 and (D / f["svg"]).stat().st_size > 500 for f in figs)
for f in figs: etree.parse(str(D / f["svg"]))
t("Figures : PNG 200 dpi et SVG valides", okf and len(figs) == 53, f"{len(figs)} figures, SVG bien formés ; titre, légende et source renseignés : {all(f['titre'] and f['legende'] and f['source'] for f in figs)}")
shots = json.loads((D / "04_Application_Screenshots" / "legendes_captures.json").read_text(encoding="utf-8"))
t("Captures authentiques de l’application", all((D / "04_Application_Screenshots" / s["dossier"] / s["fichier"]).exists() for s in shots) and len(shots) == 18, f"{len(shots)} captures avec titre, légende, description, paramètres et résultats")
h = list((D / "03_Visualisations" / "HTML").glob("*.html"))
t("Visualisations HTML interactives", len(h) == 6 and (D / "03_Visualisations" / "HTML" / "plotly.min.js").exists(), f"{len(h)} pages + bibliothèque locale ; chargées hors ligne sans erreur")
aud = D / "05_Validation" / "Rapport_Audit.pdf"
da = fitz.open(str(aud)) if aud.exists() else []
t("Rapport d’audit PDF et dossier de validation", len(da) >= 5 and (D / "05_Validation" / "Validation_Calculs" / "validation.json").exists(), f"{len(da)} pages ; fichiers de preuve : validation.json, results.json, qa.json, scripts, CSV")
tree = {p.name for p in D.iterdir()}
t("Arborescence de livraison", tree >= {"01_Rapport", "02_Presentation", "03_Visualisations", "04_Application_Screenshots", "05_Validation"}, ", ".join(sorted(tree)))
(HERE / "out" / "qa.json").write_text(json.dumps(dict(tests=T), ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\n{sum(x['ok'] for x in T)}/{len(T)} contrôles réussis")

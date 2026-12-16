"""Rapport d'audit autonome (PDF) + documentation de validation (05_Validation)."""
import json, shutil
from pathlib import Path
from docmodel import *
from render_html import build_pdf
from rp_common import *
from rp_audit import audit_rows, anomalies

HERE = Path(__file__).resolve().parent
VAL_DIR = HERE.parent / "Photovoltaic_Project_Finance" / "05_Validation"
(VAL_DIR / "Validation_Calculs").mkdir(parents=True, exist_ok=True)

d = Doc("Rapport d’audit de l’application et validation des calculs", "Montage financier d’un projet photovoltaïque : application « Montage PV Tanger »",
        dict(tag="Annexe de contrôle · décembre 2026", lines=[("Périmètre", "Dépôt site-projet5, branche refonte-verre, moteur 02-engine.js"), ("Date", "13 décembre 2026"), ("Règle", "L’application n’a pas été modifiée pendant l’audit"), ("Correction A12", "13 décembre 2026, commit 7a9d904"), ("Documentation A5", "15 décembre 2026, commit 4ca26c7")]))
d.raw("marker")
d.h(1, "Objet et méthode", numbered=False)
d.p("Ce document consigne l’audit de l’application et la validation indépendante de ses calculs, menés avant la rédaction du rapport et de la présentation. **Aucun fichier de l’application n’a été modifié** pour ce travail ; "
    "les anomalies sont documentées, non corrigées. **Deux anomalies ont été traitées ensuite**, à la demande de l’auteur du projet : A12 corrigée (commit `7a9d904`) et A5 documentée (commit `4ca26c7`, valeurs à justifier). Voir le tableau des anomalies.")
d.ul(["**Lecture du code** : moteur (`02-engine.js`), données (`01-data.js`), interface et vues (`03` à `06`), assemblage (`build.py`), test (`test.mjs`).",
      "**Exécution** : le moteur est chargé tel quel dans Node.js et appelé sur des jeux de paramètres (pont en lecture seule) ; l’interface est exécutée dans Chromium pour les captures.",
      "**Ré-implémentation indépendante** en Python (`pyengine.py`), écrite à partir de la lecture du code, comparée au moteur sur 8 cas nommés et 400 configurations aléatoires (graine 20261213).",
      "**Recalcul des indicateurs** à partir des flux bruts : VAN (NumPy), TRI (SciPy, `brentq`), DSCR, LCOE, payback.",
      "**Identités comptables** : somme des remboursements, capital final, équilibre énergétique, CFADS − service − ΔDSRA = FCFE, dotations."])
d.h(1, "Résultats de la validation numérique", numbered=False)
rows = [[c["cas"], sci(c["max_err"]), fr(c["van_js"] / 1e6, 4), fr(c["van_py"] / 1e6, 4), fr(c["dscr_js"], 6), fr(c["dscr_py"], 6)] for c in VAL["cas_nommes"]]
d.table(["Cas nommé", "Écart relatif max", "VAN moteur (M DH)", "VAN Python (M DH)", "DSCR moteur", "DSCR Python"], rows, caption="Comparaison du moteur JavaScript et de la ré-implémentation Python", widths=[34, 14, 14, 14, 12, 12], align=["l", "r", "r", "r", "r", "r"], small=True)
a = VAL["aleatoire"]
d.p(f"**{a['n']} configurations aléatoires** (puissance de 500 à 4 000 kWc, productible, PR, CAPEX, consommation, tarif, chocs de −10 % à +40 %, quotité de 0 à 90 %, maturité de 5 à 20 ans, taux de 2 à 8 %) : écart relatif maximal de **{sci(a['erreur_relative_max'])}**. "
    "Cet écart est un bruit de calcul en virgule flottante (de l’ordre du milliardième de dirham sur la dernière annuité), pas une différence de modèle.")
ind = {i["scenario"]: i for i in VAL["independants"]}
rows = []
for sc_ in "ABC":
    e = ind[sc_]["ecarts"]
    rows.append([sc_] + [sci(e[k]) if e[k] > 0 else "0" for k in ("van", "vanAct", "tri", "triAct", "dscrMin", "lcoe", "payback")])
d.table(["Montage", "VAN", "VAN act.", "TRI", "TRI act.", "DSCR min", "LCOE", "Payback"], rows, caption="Recalcul indépendant à partir des flux bruts : écarts absolus", widths=[10, 13, 13, 13, 13, 13, 13, 12], align=["c"] + ["r"] * 7, small=True)
ide = VAL["identites"][0]["tests"]
d.table(["Identité vérifiée (montage A)", "Écart"], [[k, fr(v["ecart"], 3)] for k, v in ide.items()], caption="Identités comptables", widths=[78, 22], align=["l", "r"], small=True,
        note="L’écart de 0,44 kWh sur l’équilibre énergétique (3,15 GWh) vient de l’arrondi à 8 décimales de la matrice horaire : 1,4 × 10^{−7} en relatif.")
d.h(1, "Matrice d’audit", numbered=False)
d.table(["Module", "Fonctionnalité", "Méthode de calcul", "Résultat attendu", "Résultat obtenu", "Statut"], audit_rows(), caption="Matrice d’audit de l’application", widths=[9, 14, 25, 20, 20, 12], small=True,
        note="Statuts : Validé ; Validé avec réserve ; Anomalie ; Testé (non vérifiable exactement) ; Non testé.")
d.h(1, "Anomalies et observations", numbered=False)
d.table(["N°", "Constat", "Effet", "Gravité", "Correction proposée"], anomalies(), caption="Anomalies et observations", widths=[5, 38, 24, 9, 24], small=True,
        note="Constats établis à la date de l’audit. A1 à A4 et A6 à A11 restent ouvertes ; A12 a été corrigée après l’audit (commit 7a9d904, vérifié par une relecture du site reconstruit) ; A5 a été documentée (commit 4ca26c7) sans changer les valeurs du moteur, qui restent à justifier.")
d.h(1, "Fonctionnalités testées, non testées et perspectives", numbered=False)
d.table(["Catégorie", "Contenu"], [["Existantes et testées", "Curseurs, verdict par bandes, indicateurs, comparaison hors aide, stress test, seuils, tornade, diagnostic de financement, thème clair et sombre, impression de la fiche"],
                                   ["Existante, non reproductible", "Simulation de Monte Carlo intégrée (Math.random, 2 000 tirages) : exécutée, non vérifiable à l’identique"],
                                   ["Existantes, non testées", "Copie du tableau dans le presse-papiers ; navigation par les flèches du clavier ; mode édition de développement"],
                                   ["Absentes de l’application", "Entrée P90, période de construction, valeur résiduelle, bilan, export de fichier, sculpting de la dette"],
                                   ["Améliorations recommandées", "Corriger A1, A2 ; justifier le bêta et la prime de risque (A5, documentés depuis l’audit) ; polices embarquées (A6) ; modéliser le crédit relais de TVA (A11) ; tests multiplateformes (A10)"],
                                   ["Perspectives", "Monte Carlo reproductible intégré, optimisation sous contrainte de DSCR, export, entrée P90 issue de PVGIS"]],
        caption="Statut des fonctionnalités", widths=[26, 74], small=True)
d.h(1, "Contrôle qualité des livrables", numbered=False)
d.p("Les contrôles ci-dessous ont été réellement exécutés sur les fichiers livrés (script `qa.py`, résultat en annexe du dossier de validation).")
qa = json.loads((HERE / "out" / "qa.json").read_text(encoding="utf-8")) if (HERE / "out" / "qa.json").exists() else {"tests": []}
d.table(["Contrôle", "Résultat", "Détail"], [[t["test"], "Réussi" if t["ok"] else "**ÉCHEC**", t["detail"]] for t in qa["tests"]], caption="Contrôles de qualité des livrables", widths=[38, 10, 52], small=True,
        note="Le PDF du rapport et la présentation ont été contrôlés visuellement page par page à partir de leur rendu. Les fichiers Word et PowerPoint n’ont pas pu être ouverts dans Word ni PowerPoint sur la machine de production (absence de ces logiciels) : leur structure a été vérifiée par lecture programmatique.")
build_pdf(d, VAL_DIR / "Rapport_Audit.pdf", HERE / "out" / "audit.html")
# fichiers de preuve
src = HERE / "out"
shutil.copy(src / "validation.json", VAL_DIR / "Validation_Calculs" / "validation.json")
shutil.copy(src / "results.json", VAL_DIR / "Validation_Calculs" / "results.json")
if (src / "qa.json").exists():
    shutil.copy(src / "qa.json", VAL_DIR / "Validation_Calculs" / "qa.json")
(VAL_DIR / "Validation_Calculs" / "scripts").mkdir(exist_ok=True)
for f in ("jsengine.mjs", "jsengine.py", "pyengine.py", "validate.py", "data.py", "mc.py", "extra.py"):
    shutil.copy(HERE / f, VAL_DIR / "Validation_Calculs" / "scripts" / f)
import csv
with open(VAL_DIR / "Validation_Calculs" / "validation_cas_nommes.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["cas", "ecart_relatif_max", "van_js", "van_py", "dscr_js", "dscr_py"])
    for c in VAL["cas_nommes"]:
        w.writerow([c["cas"], c["max_err"], c["van_js"], c["van_py"], c["dscr_js"], c["dscr_py"]])
print("Rapport_Audit.pdf et validation écrits")

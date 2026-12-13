"""Diagrammes d'architecture, de processus et de strategie (matplotlib, vectoriel). Lot C."""
import numpy as np
from matplotlib.patches import Polygon, Ellipse
from viz_common import *
import risques

A, B, C = (R["scen"][n] for n in NAMES)
SRC_CODE = "Analyse du code source de l’application (dépôt site-projet5, branche refonte-verre)"
SRC_AUT = "Conception de l’auteur du rapport"


def layer(ax, y, h, title, color):
    ax.add_patch(FancyBboxPatch((1, y), 98, h, boxstyle="round,pad=0,rounding_size=1.2", fc=color, ec="none", alpha=0.55, zorder=1))
    ax.text(2.2, y + h - 1.6, title, fontsize=9.5, fontweight="bold", color=PETROLE, va="top", zorder=2)


# ============================================================ D01 architecture logicielle
fig, ax = new_diagram(12, 9.1)
layer(ax, 50, 21, "PRÉSENTATION", "#E0F2FE")
box(ax, 4, 52, 28, 12, "index.html / dist/site.html", sub="page assemblée ; dist = fichier unique", bold=True)
box(ax, 35, 52, 28, 12, "assets/css/style.css", sub="thème verre clair / sombre, impression", bold=True)
box(ax, 66, 52, 30, 12, "src/*.html (9 fragments)", sub="12 sections : sommaire à diagnostic", bold=True)
layer(ax, 29, 19, "LOGIQUE D’INTERFACE (JavaScript sans dépendance)", "#DCFCE7")
box(ax, 4, 31, 22, 10.5, "03-ui.js", sub="curseurs, render(), graphiques SVG", bold=True, fc=BLANC)
box(ax, 28, 31, 22, 10.5, "04-nav.js", sub="navigation, sommaire, thème", bold=True, fc=BLANC)
box(ax, 52, 31, 22, 10.5, "05-views.js", sub="chaîne, tornade, soutenance", bold=True, fc=BLANC)
box(ax, 76, 31, 20, 10.5, "06-diag.js", sub="diagnostic de financement", bold=True, fc=BLANC)
layer(ax, 15, 12, "MOTEUR DE CALCUL (fonction pure, sans accès au DOM)", "#FEF3C7")
box(ax, 4, 16.5, 56, 7.5, "02-engine.js : engine(p, sc), dscrBand(), sansAide(), classement(), irr()", bold=True, fc=BLANC)
box(ax, 63, 16.5, 33, 7.5, "matrices horaires 12 × 24 (PROD, CONS)", fc=BLANC)
layer(ax, 1, 12, "DONNÉES", "#FCE7F3")
box(ax, 4, 2.5, 56, 7.5, "01-data.js : glossaire (55), hypothèses (HYPO), bandes DSCR, aides (AIDES)", bold=True, fc=BLANC)
box(ax, 63, 2.5, 33, 7.5, "constantes du modèle (IS, taux, indexations)", fc=BLANC)
for x_ in (15, 39, 63, 86):
    arrow(ax, x_, 24.2, x_, 30.8, color=PETROLE)
for x_ in (30, 80):
    arrow(ax, x_, 10.2, x_, 16.3, color=PETROLE)
arrow(ax, 15, 42, 15, 51.8, color=PETROLE)
arrow(ax, 50, 42, 50, 51.8, color=PETROLE)
arrow(ax, 85, 42, 85, 51.8, color=PETROLE)
ax.text(100, 70, "build.py assemble src/ + assets/ → index.html (développement)\net dist/site.html (autonome, tout en ligne)", ha="right", va="bottom", fontsize=8.2, color=ENC)
ax.text(100, 0.2, "Stockage : localStorage (thème) uniquement · aucun serveur · aucune base de données", ha="right", va="bottom", fontsize=8.2, color=ENC)
save(fig, "D01", "Architecture_Diagrams", "D01_architecture_logicielle", "Architecture logicielle de l’application",
     "Quatre couches à sens unique : données → moteur → interface → présentation. Le moteur est une fonction pure, ce qui permet de le charger tel quel dans Node pour la validation indépendante.", SRC_CODE)

# ============================================================ D02 flux de donnees
fig, ax = new_diagram(12, 6.3)
box(ax, 2, 38, 15, 10, "Curseurs\net saisies", fc="#E0F2FE", bold=True)
box(ax, 22, 38, 16, 10, "params()\nliveScen()", bold=True)
box(ax, 43, 38, 17, 10, "engine(p, sc)", fc="#FEF3C7", bold=True, sub="fonction pure")
box(ax, 65, 38, 17, 10, "Résultat\nindicateurs + y.*", bold=True, sub="26 années")
box(ax, 22, 15, 16, 10, "01-data.js\nSCEN, hypothèses", fc="#FCE7F3")
box(ax, 43, 15, 17, 10, "PROD, CONS\n12 × 24", fc="#FCE7F3")
box(ax, 65, 15, 17, 10, "render()", bold=True, fc="#DCFCE7")
box(ax, 85, 38, 13, 10, "Écran :\nKPI, verdict", fc="#DCFCE7", bold=True)
box(ax, 85, 24.5, 13, 10, "8 graphiques SVG\n+ matrice", fc="#DCFCE7", bold=True)
box(ax, 85, 11, 13, 10, "Tableaux,\nsoutenance", fc="#DCFCE7", bold=True)
arrow(ax, 17, 43, 21.8, 43)
arrow(ax, 38, 43, 42.8, 43, label="p, sc", ly=0.2)
arrow(ax, 60, 43, 64.8, 43)
arrow(ax, 73.5, 37.8, 73.5, 25.2, label="résultat")
arrow(ax, 82, 20, 84.8, 40, rad=-0.0)
arrow(ax, 82, 20, 84.8, 30)
arrow(ax, 82, 17, 84.8, 17)
arrow(ax, 38, 20, 46, 37.8, ls="--")
arrow(ax, 51.5, 25.2, 51.5, 37.8, ls="--")
arrow(ax, 73.5, 14.8, 40, 12.5, ls=":", rad=0.0)
ax.text(55, 11.2, "render() rappelle engine() pour le dimensionnement, la tornade, les seuils et la comparaison (≈ 200 appels)", ha="center", fontsize=8, color=ENC)
save(fig, "D02", "Architecture_Diagrams", "D02_flux_de_donnees", "Diagramme de flux de données",
     "Un mouvement de curseur déclenche render() : lecture des paramètres, appel du moteur, puis mise à jour de l’écran. Les graphiques de dimensionnement et de sensibilité rappellent le moteur plusieurs fois.", SRC_CODE)

# ============================================================ D03 pipeline de traitement (12 etapes)
steps = [("01", "Puissance\ninstallée"), ("02", "Production\nbrute"), ("03", "Croisement\nhoraire"), ("04", "Valorisation\npar poste"), ("05", "Économies\nannuelles"), ("06", "EBITDA"),
         ("07", "CFADS"), ("08", "Service\nde la dette"), ("09", "DSCR\nminimum"), ("10", "Flux de\nprojet"), ("11", "Flux\nactionnaire"), ("12", "APV")]
vals = [f"{fr(A['prodAn1'] / 1e3, 0)} MWh" if False else "2 000 kWc", f"{fr(A['prodAn1'] / 1e3, 0)} MWh", pc(A["tauxAuto"], 1), f"{fr(A['tarifMoyen'], 3)} DH", f"{mdh(A['ecoAn1'])} M",
        f"{mdh(A['y']['ebitda'][1])} M", f"{mdh(A['y']['cfads'][1])} M", f"{mdh(A['annuite'])} M", f"{fr(A['dscrMin'], 2)}x", f"{mdh(A['van'])} M", pc(A["triAct"], 1), f"{mdh(A['apv']['total'])} M"]
fig, ax = new_diagram(12, 6.3)
for i, ((n, t), v) in enumerate(zip(steps, vals)):
    row, col = divmod(i, 6)
    x, y = 2 + col * 16.2, 28 - row * 21
    key = n in ("03", "07", "09", "12")
    box(ax, x, y, 13.5, 14, f"{n}  {t}", fc="#FEF3C7" if key else GRIS, bold=True, fs=8.8, sub=v)
    if col < 5:
        arrow(ax, x + 13.6, y + 7, x + 16.1, y + 7)
arrow(ax, 85.5, 28, 7, 28 - 21 + 14.2, rad=0.0, ls="--", color="#94A3B8")
ax.text(50, 49.6, "Étapes clés surlignées : croisement horaire, CFADS, DSCR, APV · valeurs du cas de base, montage A", ha="center", fontsize=8.8, color=ENC)
save(fig, "D03", "Architecture_Diagrams", "D03_pipeline_calcul", "Pipeline de traitement du modèle financier",
     "Les douze étapes de la chaîne de calcul, du kWc installé à la valeur actualisée nette ajustée. Les valeurs sont celles du cas de base (montage A).", SRC_CODE + " ; moteur")

# ============================================================ D04 cas d'utilisation UML
fig, ax = new_diagram(12, 6.8)
ax.add_patch(FancyBboxPatch((24, 2), 54, 53, boxstyle="round,pad=0,rounding_size=1.5", fc="#F8FAFC", ec=PETROLE, lw=1.6))
ax.text(51, 53, "Application « Montage PV Tanger »", ha="center", fontsize=10.5, fontweight="bold", color=PETROLE)
cases = [("Paramétrer le projet", 38, 46), ("Choisir un montage (A, B, C)", 38, 39), ("Lire le verdict DSCR", 38, 32), ("Lancer un stress test", 38, 25),
         ("Lancer la simulation de Monte Carlo", 38, 18), ("Comparer les montages (APV)", 64, 46), ("Consulter hypothèses et sources", 64, 39),
         ("Lancer le diagnostic de financement", 64, 32), ("Imprimer la fiche de synthèse", 64, 25), ("Basculer le thème clair / sombre", 64, 18)]
for t, x, y in cases:
    ax.add_patch(Ellipse((x, y), 23, 5.6, fc=BLANC, ec=PETROLE, lw=1.3, zorder=3))
    ax.text(x, y, t, ha="center", va="center", fontsize=7.6, zorder=4)
def actor(x, y, label):
    ax.add_patch(Circle((x, y + 8), 1.5, fc=BLANC, ec=NUIT, lw=1.4, zorder=4))
    ax.plot([x, x], [y + 6.5, y + 2], color=NUIT, lw=1.4, zorder=4)
    ax.plot([x - 2.4, x + 2.4], [y + 5, y + 5], color=NUIT, lw=1.4, zorder=4)
    ax.plot([x, x - 2], [y + 2, y - 0.5], color=NUIT, lw=1.4, zorder=4)
    ax.plot([x, x + 2], [y + 2, y - 0.5], color=NUIT, lw=1.4, zorder=4)
    ax.text(x, y - 2.4, label, ha="center", fontsize=8.5, fontweight="bold")
actor(8, 38, "Analyste\nfinancier")
actor(8, 10, "Jury /\nbanquier")
actor(94, 28, "Industriel\n(diagnostic)")
for t, x, y in cases[:5] + cases[5:7]:
    ax.plot([10.5, x - 11.5], [42, y], color="#94A3B8", lw=0.8, zorder=2)
for t, x, y in [cases[5], cases[6], cases[9]]:
    ax.plot([10.5, x - 11.5], [14, y], color="#94A3B8", lw=0.8, zorder=2)
for t, x, y in [cases[7], cases[8], cases[9]]:
    ax.plot([91.5, x + 11.5], [33, y], color="#94A3B8", lw=0.8, zorder=2)
save(fig, "D04", "Architecture_Diagrams", "D04_cas_utilisation_uml", "Diagramme de cas d’utilisation (UML)",
     "Trois acteurs : l’analyste qui paramètre et simule, le jury ou le banquier qui lit les verdicts et compare les montages, et l’industriel qui utilise le diagnostic. Les rôles sont une modélisation de l’auteur à partir des fonctionnalités existantes.", SRC_CODE)

# ============================================================ D05 diagramme de sequence
fig, ax = new_diagram(12, 8.8)
parts = [("Utilisateur", 8), ("Curseur\n(input)", 24), ("render()\n03-ui.js", 42), ("params()\nliveScen()", 58), ("engine()\n02-engine.js", 74), ("DOM / SVG", 92)]
top = 64
for t, x in parts:
    box(ax, x - 7, top, 14, 7, t, fc="#E0F2FE", bold=True, fs=8.6)
    ax.plot([x, x], [top, 3], color="#94A3B8", lw=1, ls="--", zorder=1)
msgs = [(0, 1, "1. déplace le curseur"), (1, 2, "2. événement « input »"), (2, 3, "3. lit les curseurs"), (3, 2, "4. p, sc"), (2, 4, "5. engine(p, sc)"),
        (4, 2, "6. résultat : indicateurs, y.*"), (2, 5, "7. KPI, verdict, pastille"), (2, 2, "8. draw*() : graphiques"), (2, 4, "9. appels répétés (dimensionnement, tornade, seuils)"), (2, 5, "10. SVG et tableaux")]
y = top - 5.2
for a_, b_, t in msgs:
    xa, xb = parts[a_][1], parts[b_][1]
    if a_ == b_:
        ax.add_patch(FancyArrowPatch((xa, y), (xa, y - 3.6), arrowstyle="-|>", mutation_scale=10, connectionstyle="arc3,rad=-1.6", color=ENC, lw=1.2))
        ax.text(xa + 5.5, y - 2, t, fontsize=8, va="center")
    else:
        arrow(ax, xa, y, xb, y, label=t, fs=7.8, ls="--" if b_ < a_ else "-")
    y -= 5.6
save(fig, "D05", "Architecture_Diagrams", "D05_diagramme_sequence", "Diagramme de séquence d’un recalcul",
     "Chaque déplacement de curseur suit la même séquence ; le moteur est appelé une fois pour les indicateurs, puis environ 200 fois pour les graphiques de sensibilité (≈ 25 à 65 ms au total).", SRC_CODE)

# ============================================================ D06 processus d'aide a la decision
fig, ax = new_diagram(12, 6.4)
def diamond(ax, x, y, w, h, text, fc="#FEF3C7"):
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y + h), (x + w, y + h / 2), (x + w / 2, y)], closed=True, fc=fc, ec=PETROLE, lw=1.3, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.2, fontweight="bold", zorder=4)
box(ax, 1, 40, 14, 9, "Hypothèses\net sources", bold=True, sub="statut de chaque donnée")
box(ax, 18, 40, 14, 9, "Montage\nA, B ou C", bold=True)
box(ax, 35, 40, 14, 9, "Calcul\ndu modèle", bold=True, sub="engine()")
diamond(ax, 52, 37.5, 20, 14, "DSCR min\n≥ 1,30x ?")
box(ax, 78, 44, 20, 8, "Conforme aux cibles usuelles", fc="#DCFCE7")
diamond(ax, 52, 16, 20, 14, "VAN actionn.\n> 0 au choc ?")
box(ax, 78, 22, 20, 8, "Montage retenu\nsous conditions", fc="#DCFCE7", bold=True)
box(ax, 18, 18, 28, 9, "Stress test : choc imposé, réversible", bold=True)
box(ax, 78, 6, 20, 8, "Réajuster : maturité, quotité,\nannuité allégée, sculpting", fc="#FEE2E2")
box(ax, 1, 18, 14, 9, "Classement\nhors aide", bold=True, sub="APV hors aide non accordée")
arrow(ax, 15, 44.5, 17.8, 44.5)
arrow(ax, 32, 44.5, 34.8, 44.5)
arrow(ax, 49, 44.5, 51.8, 44.5)
arrow(ax, 72, 46, 77.8, 47, label="oui")
arrow(ax, 62, 37.3, 62, 30.4, label="non / vigilance")
arrow(ax, 52, 23, 46.2, 22.5)
arrow(ax, 72, 23, 77.8, 25, label="oui")
arrow(ax, 62, 15.8, 85, 14.2, label="non", rad=0.0)
arrow(ax, 85, 6, 33, 44, ls="--", color="#94A3B8", rad=-0.28)
arrow(ax, 18, 22.5, 15.2, 22.5)
arrow(ax, 8, 27.2, 8, 39.8, ls=":")
ax.text(50, 3, "Boucle de réajustement : on modifie la structure puis on recalcule. Les bandes DSCR sont des sources secondaires (statut À vérifier).", ha="center", fontsize=8.2, color=ENC)
save(fig, "D06", "Architecture_Diagrams", "D06_processus_aide_decision", "Processus d’aide à la décision",
     "Le décideur part des hypothèses sourcées, calcule, lit la bande DSCR, applique un choc imposé puis classe les montages hors aide non accordée. Un DSCR insuffisant renvoie à un réajustement de la structure.", SRC_AUT)

# ============================================================ D07 ecosysteme Project Finance (proposition theorique)
fig, ax = new_diagram(12, 7.8)
box(ax, 38, 26, 24, 12, "SPV\nsociété de projet", fc="#FEF3C7", bold=True, fs=10.5, lw=2.2)
box(ax, 3, 46, 24, 9, "Sponsor : maison mère\n(usine)", bold=True)
box(ax, 38, 50, 24, 9, "Prêteurs\n(banque, prêt vert)", bold=True)
box(ax, 73, 46, 24, 9, "Investisseurs\nen fonds propres", bold=True)
box(ax, 3, 26, 24, 9, "Contrat EPC\n(construction)", fc=GRIS)
box(ax, 73, 26, 24, 9, "Contrat O&M\n(exploitation)", fc=GRIS)
box(ax, 3, 6, 24, 9, "Contrat de fourniture\nd’électricité (PPA)", fc=GRIS)
box(ax, 38, 6, 24, 9, "Assureurs", fc=GRIS)
box(ax, 73, 6, 24, 9, "Fournisseurs\n(modules, onduleurs)", fc=GRIS)
arrow(ax, 27, 50, 38, 36, label="fonds propres", fs=7.8, lx=-1, ly=2)
arrow(ax, 73, 50, 62, 33, label="fonds propres", fs=7.8)
arrow(ax, 50, 49.8, 50, 38.2, label="prêt")
arrow(ax, 46, 38.2, 46, 49.8, label="service de la dette", ls="--", lx=-8)
arrow(ax, 27, 30.5, 38, 31.5, label="CAPEX")
arrow(ax, 62, 31.5, 73, 30.5, label="O&M")
arrow(ax, 38, 28, 27, 12.5, label="électricité", fs=7.8)
arrow(ax, 27, 9, 38, 27, label="paiement du PPA", ls="--", fs=7.8, lx=3)
arrow(ax, 50, 15.2, 50, 25.8, label="polices")
arrow(ax, 85, 15.2, 20, 25.8, ls=":", color="#94A3B8")
arrow(ax, 8, 46, 8, 35.2, ls=":", color=ROUGE)
ax.text(9, 41, "garantie\nmaison mère", fontsize=7.6, color=ROUGE, va="center")
ax.add_patch(FancyBboxPatch((1.5, 2), 97, 58.5, boxstyle="round,pad=0,rounding_size=1.5", fc="none", ec=ROUGE, lw=1.4, ls="--"))
ax.text(50, 61.5, "PROPOSITION THÉORIQUE : cette structure n’est pas mise en place ; le montage B la modélise", ha="center", fontsize=9.2, fontweight="bold", color=ROUGE)
save(fig, "D07", "Architecture_Diagrams", "D07_ecosysteme_project_finance", "Écosystème Project Finance : relations contractuelles et flux financiers",
     f"Le montage B du modèle correspond à cette structure : quotité 75 %, taux 5,0 %, maturité 15 ans, frais 1,5 %, structuration {mdh(B['params']['struct'])} M DH et DSRA de 6 mois. "
     "L’acheteur d’électricité étant la maison mère, les prêteurs portent de fait le risque de crédit de l’industriel. Structure proposée, non existante.", SRC_AUT + " ; paramètres du montage B")

# ============================================================ D08 cartographie des acteurs
fig, ax = plt.subplots(figsize=(9.4, 6.4))
actors = [("Direction de l’usine\n(sponsor, client)", 0.92, 0.95), ("Banque partenaire", 0.80, 0.88), ("Distributeur / SRM\n(raccordement)", 0.55, 0.72), ("ANRE, ministère\n(réglementation)", 0.30, 0.85),
          ("BERD, Tamwilcom, CAM\n(aides et lignes vertes)", 0.60, 0.50), ("EPC et O&M", 0.78, 0.45), ("Assureurs", 0.38, 0.35), ("Équipe projet, jury", 0.88, 0.25)]
ax.axhline(0.5, color="#CBD5E1", lw=1)
ax.axvline(0.5, color="#CBD5E1", lw=1)
for n_, x, y in actors:
    ax.scatter([x], [y], s=210, color=PETROLE if x > 0.5 and y > 0.5 else TURQ, zorder=4, edgecolor=BLANC, lw=1.5)
    ax.text(x, y - 0.045, n_, ha="center", va="top", fontsize=8.6)
for t, x, y in [("À gérer de près", 0.97, 1.0), ("À tenir satisfaits", 0.03, 1.0), ("À informer", 0.97, 0.02), ("À surveiller", 0.03, 0.02)]:
    ax.text(x, y, t, ha="right" if x > 0.5 else "left", va="top" if y > 0.5 else "bottom", fontsize=9.5, fontweight="bold", color="#64748B")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.04)
ax.set_xlabel("Intérêt pour le projet")
ax.set_ylabel("Influence sur la décision")
ax.set_xticks([])
ax.set_yticks([])
ax.grid(False)
ax.set_title("Cartographie des parties prenantes (influence × intérêt)")
save(fig, "D08", "Architecture_Diagrams", "D08_cartographie_acteurs", "Cartographie des acteurs",
     "Positions qualitatives de l’auteur, à valider avec l’équipe. La banque et la direction de l’usine décident ; le distributeur et le régulateur conditionnent le raccordement et le cadre d’injection.", SRC_AUT)

# ============================================================ D09 mind map
fig, ax = new_diagram(12, 7.4)
cx, cy = 50, 30.5
box(ax, cx - 10, cy - 5, 20, 10, "Montage financier\nphotovoltaïque", fc=PETROLE, tc=BLANC, bold=True, fs=10.5, lw=0, r=3)
left = [("Besoin de financement", ["CAPEX clé en main", "Études 5 %", "TVA préfinancée", "Frais, structuration, DSRA"], PETROLE),
        ("Sources", ["Fonds propres", "Dette bancaire", "Prêt vert", "Aides, leasing, PPA"], TURQ),
        ("Contraintes", ["DSCR et covenant", "Maturité et différé", "Fiscalité (IS 20 %)", "Plafond d’injection 20 %"], "#B45309")]
right = [("Indicateurs", ["VAN, TRI", "APV", "LCOE", "DSCR, payback"], VERT),
         ("Risques", ["Production", "Prix de l’électricité", "Taux, CAPEX", "Contrepartie"], ROUGE),
         ("Décision", ["Montage A recalibré", "Prêt vert si accordé", "Stress test", "Réajustement"], NUIT)]
for side, items in (("L", left), ("R", right)):
    for k, (name, leaves, col) in enumerate(items):
        by = [51, 30.5, 10][k]
        bx = 26 if side == "L" else 62
        arrow(ax, cx - 10 if side == "L" else cx + 10, cy, bx + (14 if side == "L" else 0), by, color=col, lw=2.2, style="-")
        box(ax, bx, by - 3, 14, 6, name, fc=col, tc=BLANC, bold=True, fs=8.6, lw=0, r=2)
        for j, lf in enumerate(leaves):
            ly = by + (1.5 - j) * 3.6
            if side == "L":
                ax.plot([bx, bx - 2.5], [by, ly], color=col, lw=1)
                ax.text(bx - 3, ly, lf, ha="right", va="center", fontsize=8.3)
            else:
                ax.plot([bx + 14, bx + 16.5], [by, ly], color=col, lw=1)
                ax.text(bx + 17, ly, lf, ha="left", va="center", fontsize=8.3)
save(fig, "D09", "Architecture_Diagrams", "D09_mind_map_montage", "Mind map du montage financier",
     "Les six dimensions du montage : ce qu’il faut financer, avec quoi, sous quelles contraintes, comment le mesurer, quels risques couvrir et quelle décision en sortir.", SRC_AUT)

# ============================================================ D10 roadmap d'implementation (indicative)
tasks = [("Simulation PVGIS, devis EPC (2 à 3)", 0, 2.5), ("Diagnostic énergétique (PACT’Décarbonation, si éligible)", 0, 3), ("Dossier de financement (banque partenaire, aides)", 1, 3),
         ("Demande d’accord de raccordement (SRM)", 1, 4), ("Contrats EPC et O&M", 3, 2), ("Construction et installation", 5, 4), ("Mise en service et réception", 9, 1),
         ("Vérification du projet et versement des primes", 10, 2), ("Exploitation (25 ans)", 10, 2.5)]
fig, ax = plt.subplots(figsize=(11.5, 4.9))
cols_ = [TURQ, TURQ, SOLEIL, SOLEIL, PETROLE, VERT, VERT, SOLEIL, NUIT]
for i, (t, s0, d) in enumerate(tasks):
    ax.barh(len(tasks) - 1 - i, d, left=s0, color=cols_[i], height=0.55, zorder=3)
ax.set_yticks(range(len(tasks)))
ax.set_yticklabels([t[0] for t in tasks][::-1], fontsize=9)
ax.set_xlabel("Mois à partir de la décision d’investir (durées indicatives)")
ax.set_xlim(0, 13)
ax.axvline(5, color=ROUGE, ls="--", lw=1.4)
ax.text(5.1, len(tasks) - 0.35, "commande des équipements :\ndossier bancaire ouvert avant", fontsize=8.3, color=ROUGE, va="top")
ax.set_title("Feuille de route d’implémentation du projet réel")
ax.grid(axis="y", visible=False)
save(fig, "D10", "Architecture_Diagrams", "D10_roadmap", "Roadmap d’implémentation",
     "Ordre des étapes et durées d’ordre de grandeur, à confirmer avec les prestataires et la banque. L’enchaînement impératif : dossier de financement et accord de raccordement avant la commande des équipements (condition de certaines aides).", SRC_AUT + " ; durées non sourcées (hypothèses)")

# ============================================================ D11 cycle de vie
fig, ax = new_diagram(12, 4.6)
ax.plot([4, 96], [26, 26], color=NUIT, lw=3, zorder=2)
phases = [(4, 16, "Développement\net financement", TURQ), (16, 24, "Construction\n(hors modèle)", "#94A3B8"), (24, 96, "Exploitation : 25 ans de production", VERT)]
for x0, x1, t, c in phases:
    ax.add_patch(Rectangle((x0, 29), x1 - x0, 8, fc=c, ec=BLANC, lw=2, alpha=0.9, zorder=3))
    ax.text((x0 + x1) / 2, 33, t, ha="center", va="center", fontsize=8.6, fontweight="bold", color=BLANC)
def yr(t):
    return 24 + t / 25 * 72
events = [(0, "t = 0\ninvestissement", 20, ROUGE), (1, "an 1\ndifféré", 14, SOLEIL), (2, "an 2\n1er remboursement\nDSCR min A", 6, ROUGE), (10, "an 10\nfin de la dette A", 14, PETROLE),
          (13, "an 13\nremplacement\nonduleurs", 6, ROUGE), (20, "an 20\nfin d’amortissement\ncomptable", 14, PETROLE), (25, "an 25\nfin de l’horizon\n(valeur résiduelle\nnon modélisée)", 3, "#64748B")]
for t, lab, dy, c in events:
    x = yr(t) if t > 0 else 24
    ax.plot([x, x], [26, 26 - dy * 0.6], color=c, lw=1.4)
    ax.scatter([x], [26], s=55, color=c, zorder=4)
    ax.text(x, 26 - dy * 0.6 - 0.8, lab, ha="center", va="top", fontsize=7.8, color=NUIT)
save(fig, "D11", "Architecture_Diagrams", "D11_cycle_de_vie", "Cycle de vie de l’investissement",
     "Le modèle commence à l’année 0 (décaissement) et ne représente ni la période de construction, ni les intérêts intercalaires, ni la valeur résiduelle ou le démantèlement : limites documentées au chapitre 6.", SRC_CODE)

# ============================================================ D12 matrice de decision (notes calculees par regle)
import jsengine as J
import textwrap
def run(sc, over=None):
    return J.run(sc=sc, over=over or {}, fields=["vanAct", "triAct", "dscrMin"])
cand = {"A · Corporate\n(70 %, 10 ans)": run(0), "A recalibré\n(75 %, 12 ans)": run(0, dict(quotite=0.75, mat=12)),
        "B · SPV\n(75 %, 15 ans)": run(1), "C · Prêt vert,\nchiffré hors aide": run(2, dict(taux=R["K"]["TAUX_MARCHE"]))}
bandes = {b["id"]: i + 1 for i, b in enumerate(R["DSCR_BANDS"])}
def band_score(x):
    for i, b in enumerate(R["DSCR_BANDS"]):
        if (b.get("min") is None or x >= b["min"]) and (b.get("max") is None or x < b["max"]):
            return i + 1
vals = [c["vanAct"] for c in cand.values()]
vmin, vmax = min(vals), max(vals)
qual = {  # notes qualitatives de l'auteur (1 defavorable ... 5 favorable) : capacite d'endettement preservee, simplicite, independance vis-a-vis d'une aide
    "A · Corporate\n(70 %, 10 ans)": (2, 5, 5), "A recalibré\n(75 %, 12 ans)": (2, 5, 5), "B · SPV\n(75 %, 15 ans)": (4, 2, 5), "C · Prêt vert,\nchiffré hors aide": (2, 4, 1)}
crit = [("Valeur actionnaire\n(VAN actionnaire)", 30, "calculé"), ("Bancabilité\n(bande du DSCR min)", 30, "calculé"), ("Capacité d’endettement\npréservée", 10, "qualitatif"),
        ("Simplicité de mise\nen œuvre", 15, "qualitatif"), ("Indépendance vis-à-vis\nd’une aide", 15, "qualitatif")]
M, tot = [], {}
for k, c in cand.items():
    sc_ = [round(1 + 4 * (c["vanAct"] - vmin) / (vmax - vmin), 1), band_score(c["dscrMin"])] + list(qual[k])
    M.append(sc_)
    tot[k] = sum(v * w for v, (_, w, _) in zip(sc_, crit)) / 100
M = np.array(M, dtype=float)
fig, ax = plt.subplots(figsize=(12.6, 4.3))
ax.imshow(M, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("m", ["#FCA5A5", "#FDE68A", "#6EE7B7"]), vmin=1, vmax=5, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, fr(M[i, j], 1) if j == 0 else str(int(M[i, j])), ha="center", va="center", fontsize=12.5, fontweight="bold")
    ax.text(M.shape[1] - 0.35, i, fr(tot[list(cand)[i]], 2), ha="left", va="center", fontsize=13, fontweight="bold", color=PETROLE)
ax.set_xticks(range(len(crit)))
ax.set_xticklabels([f"{c}\n{w} % · {t}" for c, w, t in crit], fontsize=8.6)
ax.xaxis.tick_top()
ax.set_yticks(range(len(cand)))
ax.set_yticklabels(list(cand), fontsize=9.3)
ax.text(M.shape[1] - 0.35, -0.95, "Score pondéré\n(sur 5)", fontsize=9.5, fontweight="bold", color=PETROLE, ha="left")
ax.grid(False)
ax.set_xlim(-0.5, M.shape[1] + 0.9)
res_ = {k.replace("\n", " "): fr(v, 2) for k, v in tot.items()}
save(fig, "D12", "Architecture_Diagrams", "D12_matrice_decision", "Matrice de décision multicritère",
     "Valeur actionnaire (note 1 à 5 proportionnelle à la VAN actionnaire) et bancabilité (rang de la bande DSCR) sont calculées par le moteur ; les trois autres critères sont des notes qualitatives de l’auteur. "
     "Scores pondérés : " + " ; ".join(f"{k} {v}" for k, v in res_.items()) + ". Seules les options modélisées sont notées ; fonds propres seuls, leasing et PPA sont traités qualitativement au chapitre 3.",
     SRC_AUT + " ; indicateurs : moteur de l’application")
R["decision"] = dict(opts={k.replace("\n", " "): dict(scores=[float(x) for x in M[i]], total=tot[k], vanAct=cand[k]["vanAct"], dscrMin=cand[k]["dscrMin"], triAct=cand[k]["triAct"])
                           for i, k in enumerate(cand)}, criteres=[(c.replace("\n", " "), w, t) for c, w, t in crit])
import json as _json
(OUT / "decision.json").write_text(_json.dumps(R["decision"], ensure_ascii=False, indent=1), encoding="utf-8")

# ============================================================ D13 architecture fonctionnelle d'une installation PV
fig, ax = new_diagram(12, 6.2)
chain = [("Modules\nphotovoltaïques", "courant continu", 2), ("Onduleurs", "DC → AC", 22), ("Poste de transformation\nMT / BT", "raccordement MT", 42), ("Comptage\nbidirectionnel", "énergie produite\net injectée", 62)]
for t, s_, x in chain:
    box(ax, x, 26, 17, 12, t, fc="#E0F2FE", bold=True, fs=8.8, sub=s_)
for x in (19.2, 39.2, 59.2):
    arrow(ax, x, 32, x + 2.6, 32)
box(ax, 83, 36, 15, 9, "Usine\n(charge MT)", fc="#DCFCE7", bold=True, sub="autoconsommation")
box(ax, 83, 21, 15, 9, "Réseau\nde distribution", fc="#FEF3C7", bold=True, sub="excédent ≤ 20 %")
arrow(ax, 79.2, 34, 82.8, 40, label="autoconsommé")
arrow(ax, 79.2, 30, 82.8, 25.5, label="injecté")
arrow(ax, 91, 29.8, 91, 36, style="<|-|>", color="#94A3B8", ls=":")
box(ax, 22, 6, 36, 8, "Supervision et maintenance (O&M)", fc=GRIS, sub="remplacement des onduleurs en année 13")
ax.plot([30.5, 30.5], [14, 25.8], color="#94A3B8", ls=":")
save(fig, "D13", "Architecture_Diagrams", "D13_architecture_installation_pv", "Architecture fonctionnelle de l’installation photovoltaïque",
     "Schéma générique d’une centrale en autoconsommation raccordée en moyenne tension : l’énergie produite alimente d’abord l’usine ; l’excédent est injecté dans la limite de 20 % de la production annuelle. Schéma de principe, sans dimensionnement d’équipement.", SRC_AUT)

# ============================================================ D14 architecture des modules financiers
fig, ax = new_diagram(12, 6.6)
mods = [("Énergie", "matrices 12 × 24\nautoconsommation, excédent", 2, 36), ("Revenus", "économies par poste,\nventes, frais réseau", 21, 36), ("Charges", "O&M, assurance,\nremplacement an 13", 40, 36),
        ("Fiscalité", "dotations, IS,\nreport de déficit", 59, 36), ("Dette", "annuité, intérêts, DSRA,\ncrédit de TVA", 78, 36),
        ("Flux", "FCFF, CFADS, FCFE", 21, 12), ("Indicateurs", "VAN, TRI, DSCR,\nLCOE, APV, payback", 52, 12)]
for t, s_, x, y in mods:
    box(ax, x, y, 17, 14, t, fc="#FEF3C7" if t in ("Flux", "Indicateurs") else "#E0F2FE", bold=True, fs=9.5, sub=s_)
for x in (19.2, 38.2, 57.2, 76.2):
    arrow(ax, x, 43, x + 1.6, 43)
for x in (11, 30, 49, 68, 86):
    arrow(ax, x + 0.5, 35.8, 30 if x < 60 else 37, 26.4, color="#94A3B8")
arrow(ax, 38.2, 19, 51.8, 19)
box(ax, 78, 12, 20, 14, "Cas de référence\net chocs", fc=GRIS, bold=True, sub="production, tarif, CAPEX,\ntaux, O&M")
arrow(ax, 78, 19, 69.2, 19, ls="--")
save(fig, "D14", "Architecture_Diagrams", "D14_architecture_modules_financiers", "Architecture des modules financiers",
     "Cinq modules alimentent le module de flux, qui produit les indicateurs. Les chocs du stress test s’appliquent aux entrées sans modifier le cas de référence.", SRC_CODE)

dump_registry()
print(len(FIGS), "diagrammes")

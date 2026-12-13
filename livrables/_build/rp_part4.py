"""Rapport : chapitre 7, conclusion generale et annexes."""
import numpy as np
from docmodel import *
from rp_common import *
import risques


def amort_rows(s, years):
    rows = []
    for t in years:
        g = lambda k: (s["y"][k][t] or 0.0)
        rows.append([str(t), fr(g("cap_deb") / 1e6, 3), fr(g("interets") / 1e6, 3), fr(g("remb") / 1e6, 3), fr(g("service") / 1e6, 3), fr(g("cap_fin") / 1e6, 3), fr(g("cfads") / 1e6, 3), fr(s["y"]["dscr"][t], 2) if s["y"]["dscr"][t] else "—"])
    return rows


def build(d):
    # ============================================================ chapitre 7
    d.h(1, "Impact environnemental et recommandations stratégiques")
    d.h(2, "Impact environnemental")
    ec, eh = ES["central"], ES["haut"]
    d.p(f"Sur 25 ans, la centrale injecte dans l’usine et sur le réseau {fr(ES['useful_total'] / 1e6, 1)} GWh d’électricité renouvelable (production utile, dégradation comprise). "
        f"Avec un facteur d’émission du réseau marocain de 536 gCO₂eq/kWh, les **émissions opérationnelles évitées** sont de {F['co2']} tCO₂ sur 25 ans, soit {F['co2an1']} tCO₂ la première année ; "
        f"avec le facteur haut de 720 g, de {fr(eh['avoided_total_t'], 0)} tCO₂. L’**empreinte de cycle de vie** de la centrale, en retenant la borne haute de la fourchette de NREL (36 gCO₂e/kWh), est de {fr(ec['lifecycle_t'], 0)} tCO₂ : "
        f"le bilan net est de {F['co2net']} tCO₂ et le temps de retour carbone de {fr(ec['payback_carbone_ans'], 1)} an.")
    d.box("Précautions sur les facteurs d’émission", "Les deux facteurs du réseau marocain proviennent de sources secondaires (LowCarbonPower, pour les douze mois d’avril 2025 à mars 2026 ; Climate Analytics, pour 2019) : statut **À confirmer** ; "
          "aucune valeur institutionnelle lisible n’a été obtenue. La fourchette de cycle de vie de NREL concerne des centrales américaines : sa transposition à des modules fabriqués hors du Maroc n’est pas vérifiée. "
          "Le facteur du réseau diminuera avec la part des renouvelables et la sortie du charbon prévue en 2040 : les émissions évitées des dernières années seront plus faibles que ce calcul à facteur constant.", "warn")
    d.fig(FG["E08"], 1.0)
    d.h(2, "Indicateurs ESG et financement durable")
    d.table(["Dimension", "Indicateur", "Valeur", "Statut"],
            [["Environnement", "Électricité renouvelable produite (25 ans)", f"{fr(ES['useful_total'] / 1e6, 1)} GWh", "Calculé par le moteur"],
             ["Environnement", "Émissions évitées (facteur central)", f"{F['co2']} tCO₂", "À confirmer (facteur)"],
             ["Environnement", "Part de la consommation couverte", F["couv"], "Calculé par le moteur"],
             ["Environnement", "Recyclage des modules, fin de vie", "Non modélisé", "À documenter"],
             ["Social, gouvernance", "Emplois, conformité, gouvernance", "Non évalués", "Hors périmètre de l’application"]],
            caption="Indicateurs ESG documentés", widths=[20, 38, 22, 20], small=True)
    d.p("Le rapport ne revendique aucune certification ESG ni aucune éligibilité à un financement vert. Parmi les dispositifs identifiés, seul GEFF III est a priori accessible à l’usine du cas d’étude, "
        "sous réserve de la liste de technologies éligibles et de l’effectif (chapitre 3). Le prêt vert supposé par le montage C n’est pas accordé.")
    d.h(2, "Viabilité globale du projet")
    d.table(["Dimension", "Constat", "Niveau"],
            [["Économique", f"VAN du projet {F['van']}, TRI {F['tri']}, LCOE {F['lcoe']} contre {F['tarif']} DH/kWh évités ; probabilité de VAN négative {F['mc_neg']}", "Solide"],
             ["Bancabilité", f"DSCR minimal {F['dscr']} (vigilance) ; {F['mc_d120']} de probabilité de passer sous 1,20x ; remède : recalibrage ({F['rc_dscr']})", "Fragile, corrigeable"],
             ["Technique", "Production prudente de 5 % par rapport à PVGIS ; remplacement des onduleurs en année 13 provisionné", "Maîtrisé"],
             ["Réglementaire", "Accord de raccordement ; plafond d’injection de 20 % non contraignant (excédent de 2,7 %) ; risque de décret à suivre", "Maîtrisé"],
             ["Aides", "Aucune comptée dans le cas de base ; GEFF III à confirmer", "Upside, non acquis"],
             ["Environnemental", f"{F['co2']} tCO₂ évitées sur 25 ans (facteur central, à confirmer)", "Positif"]],
            caption="Viabilité par dimension", widths=[18, 62, 20], small=True)
    d.h(2, "Recommandations stratégiques")
    d.ol([f"**Retenir la structure corporate recalibrée** : 75 % de dette sur 12 ans à 4,65 % (DSCR minimal {F['rc_dscr']}, TRI actionnaire {F['rc_tri']}), sous réserve de l’accord de la banque, qui reste à obtenir.",
          "**Ne pas compter le prêt vert** dans le plan de financement tant qu’il n’est pas accordé ; le présenter comme un gain potentiel.",
          "**Remplacer le productible par une simulation PVGIS horaire du site** et obtenir une valeur P90 : c’est la donnée qui manque pour répondre à l’exigence usuelle des prêteurs.",
          "**Obtenir deux ou trois devis EPC** pour remplacer le CAPEX de 8 000 DH/kWc, qui pèse environ 76 % du LCOE, et ventiler le CAPEX par équipement.",
          "**Provisionner le remplacement des onduleurs** (année 13) par un compte dédié ou un contrat de maintenance à disponibilité garantie, pour éviter la falaise de DSCR.",
          "**Ouvrir le dossier bancaire et la demande d’accord de raccordement avant la commande** des équipements, condition de plusieurs aides.",
          "**Suivre le second décret** relatif au plafond d’injection : l’excédent est faible, l’exposition l’est aussi.",
          "**Corriger les anomalies A1, A2, A5, A6 et A11** de l’application avant tout usage au-delà du cas d’étude."])
    d.fig(FG["D09"], 0.95)
    d.h(2, "Roadmap d’implémentation")
    d.p("La feuille de route ci-dessous est indicative : les durées sont des ordres de grandeur à confirmer avec les prestataires et la banque. L’enchaînement, lui, est impératif : dossier de financement et accord de raccordement avant la commande des équipements.")
    d.fig(FG["D10"], 1.0)

    # ============================================================ conclusion
    d.h(1, "Conclusion générale", numbered=False)
    d.p(f"**Synthèse.** Le projet est rentable avant financement (VAN {F['van']}, TRI {F['tri']}) et crée de la valeur pour l’actionnaire (TRI {F['triact']}). "
        f"Il est cependant plus fragile qu’il n’y paraît du côté de la dette : le DSCR minimal du montage de référence ({F['dscr']}) est en zone de vigilance, et il passe sous 1,20x dans {F['mc_d120']} des tirages d’une simulation de 10 000 tirages.")
    d.p(f"**Réponse à la problématique.** Le montage optimal est une structure corporate, simple et peu coûteuse, dont la dette est recalibrée à 75 % sur 12 ans : elle améliore à la fois le rendement ({F['rc_tri']}) et la couverture ({F['rc_dscr']}), "
        f"et ramène la probabilité de passer sous 1,20x de {F['mc_d120']} à {F['rc_d120']} (sous 1,00x : de {F['mc_d1']} à {F['rc_d1']}). La société de projet (montage B) est pénalisée par ses coûts fixes et par la coïncidence de sa maturité avec l’année 13 ; le prêt vert (montage C) n’est pas accordé et ne peut donc pas fonder le classement.")
    d.p("**Apports financiers.** Un classement des montages hors aide non accordée ; des seuils de rentabilité et de bancabilité distincts ; une optimisation sous contrainte de DSCR qui révèle une falaise à 13 ans ; des indicateurs complémentaires (WACC, indice de profitabilité, LLCR, PLCR) ; une simulation de Monte Carlo reproductible. "
        "**Apports technologiques.** Un moteur pur, validé par recalcul indépendant à 1e-9 près ; douze anomalies documentées sans toucher au code ; un diagnostic de financement pour d’autres sites.")
    d.p("**Limites.** Production au P50 seulement, pas de période de construction ni de valeur résiduelle, aides non confirmées, facteurs d’émission de sources secondaires, consommation fictive, décret d’application à vérifier au Bulletin officiel. "
        "**Perspectives.** P90 sourcé, simulation PVGIS horaire, modélisation du crédit relais de TVA, sculpting de la dette, export des résultats et tests multiplateformes.")

    # ============================================================ annexes
    d.h(1, "Annexe A — Dictionnaire des données", numbered=False)
    P_ = [["kwc", "Puissance installée", "kWc", "2 000", "500 à 4 000 (pas de 100)", "Hypothèse"], ["prodspec", "Productible brut", "kWh/kWc/an", "1 950", "1 500 à 2 200", "Hypothèse"],
          ["pr", "Performance ratio", "%", "82", "70 à 100", "Hypothèse"], ["capex", "CAPEX clé en main", "DH/kWc", "8 000", "5 000 à 12 000", "Hypothèse"],
          ["conso", "Consommation de l’usine", "GWh/an", "8", "3 à 20", "Fictif"], ["tarif", "Tarif évité, heures pleines", "DH/kWh HT", "0,8418", "0,60 à 1,20", "Réel"],
          ["quotite", "Quotité de dette", "%", "70", "0 à 90", "Hypothèse"], ["taux", "Taux d’intérêt", "pb", "465", "200 à 800 (pas de 5)", "Réel (4,65 %)"],
          ["maturite", "Maturité", "ans", "10", "5 à 20", "Hypothèse"], ["dscrc", "Covenant saisi", "x", "1,20", "1,00 à 1,80", "Hypothèse"],
          ["chocp, choct", "Baisse de production, de tarif", "%", "0", "0 à 40", "Choc imposé"], ["chocc", "Hausse du CAPEX", "%", "0", "0 à 40", "Choc imposé"], ["choci", "Hausse des taux", "pb", "0", "0 à 400 (pas de 25)", "Choc imposé"],
          ["chocom", "Hausse de l’O&M", "fraction", "0", "non exposé par un curseur", "Choc imposé"]]
    d.table(["Nom", "Libellé", "Unité", "Défaut", "Plage du curseur", "Statut"], P_, caption="Paramètres d’entrée", widths=[13, 28, 12, 10, 22, 15], small=True)
    O_ = [["prodAn1, autoT, excT, inject", "Production, énergie autoconsommée, excédent, énergie injectée", "kWh"], ["tauxAuto, couverture", "Part de la production autoconsommée ; part de la consommation couverte", "fraction"],
          ["ecoAn1, tarifMoyen", "Économies de l’année 1 ; tarif évité moyen", "DH ; DH/kWh"], ["capexHT, dette, fp, annuite, taux", "CAPEX hors taxes, dette, fonds propres, annuité, taux", "DH ; fraction"],
          ["van, vanAct, tri, triAct", "VAN et TRI du projet et de l’actionnaire", "DH ; fraction"], ["dscrMin, dscrSansRempl", "DSCR minimal ; DSCR minimal hors année 13", "x"],
          ["lcoe, payback", "Coût actualisé du kWh ; année de récupération actualisée", "DH/kWh ; an"], ["apv {base, bouclier, bonif, prime, frais, total}", "Décomposition de l’APV", "DH"],
          ["y {prod, cfads, service, dscr, ebitda, fcff, fa, interets, df, couts}", "Séries annuelles de l’année 0 à 25 (fa = flux actionnaire)", "DH ; kWh"]]
    d.table(["Sortie du moteur", "Définition", "Unité"], O_, caption="Sorties du moteur", widths=[34, 50, 16], small=True)
    kk = [["IS", "20 %", "Taux d’impôt sur les sociétés"], ["R", "7 %", "Taux d’actualisation du projet"], ["Ke", "8,789 %", "2,939 % + 0,90 × 6,5 %"], ["Taux de marché", "4,65 %", "Crédits à l’équipement"],
          ["Plafond d’injection", "20 %", "De la production annuelle"], ["Rachat", "0,21 / 0,18 DH/kWh", "Pointe / hors pointe"], ["Tarif d’utilisation du réseau", "0,0607 DH/kWh", "Sur l’énergie injectée"],
          ["Dégradation, perte de première année", "0,5 % ; 1,5 %", "Par an ; une fois"], ["O&M, assurance", "1,5 % ; 0,4 %", "Du CAPEX HT, indexés de 2 %"], ["Remplacement", "10 % en année 13", "Du CAPEX clé en main, indexé"],
          ["Études, TVA", "5 % ; 20 %", "Du CAPEX clé en main ; du CAPEX HT"], ["Amortissement", "20 ans", "Linéaire"], ["Ratios de tarif", "pointe ×1,4015 ; creuses ×0,7324", "Par rapport aux heures pleines"]]
    d.table(["Constante", "Valeur", "Note"], kk, caption="Constantes du moteur", widths=[34, 28, 38], small=True)

    d.h(1, "Annexe B — Documentation des formules", numbered=False)
    FM = [["Production, année 1", "P × Y_{brut} × PR × (1 − p_{1}) × (1 − choc)", "02-engine.js"], ["Production, année t", "E_{1} × (1 − δ)^{t−1}", "02-engine.js"], ["Autoconsommation", "Σ_{m,h} min(PROD_{m,h} × E_{1}, CONS_{m,h} × C)", "02-engine.js"],
          ["Économies de l’année 1", "(P_{pointe} × t_{P} + P_{HP} × t_{HP} + P_{HC} × t_{HC}) × (1 − choc de tarif)", "02-engine.js"], ["CAPEX HT", "P × CAPEX × (1 + 5 %) × (1 + choc)", "02-engine.js"],
          ["Annuité", "D × τ / (1 − (1 + τ)^{−n}), n = maturité − différé", "02-engine.js"], ["CFADS", "EBITDA + IS payé − intérêts du crédit de TVA", "02-engine.js"], ["FCFE", "CFADS − service − ΔDSRA", "02-engine.js"],
          ["FCFF", "EBITDA − IS théorique sans dette + variation de BFR (TVA)", "02-engine.js"], ["VAN projet", "Σ FCFF_{t} / 1,07^{t}", "02-engine.js"], ["VAN actionnaire", "Σ FCFE_{t} / (1 + Ke)^{t}", "02-engine.js"],
          ["TRI", "Dichotomie sur [−0,9 ; 2] ; 0 si aucune racine", "02-engine.js (irr)"], ["DSCR", "min_{t} CFADS_{t} / service_{t}", "02-engine.js"], ["LCOE", "(CAPEX + Σ coûts × df) / Σ production × df", "02-engine.js"],
          ["APV", "VAN + bouclier + bonification + prime − frais", "02-engine.js"], ["Classement hors aide", "tri décroissant de l’APV réévalué au taux de marché", "02-engine.js (classement)"],
          ["Bande de DSCR", "premier intervalle de DSCR_BANDS contenant la valeur", "02-engine.js (dscrBand)"], ["IP (rapport)", "1 + VAN / I_{0}", "rapport"], ["ROI (rapport)", "(Σ_{t≥1} FCFF − I_{0}) / I_{0}", "rapport"],
          ["LLCR, PLCR (rapport)", "VA(CFADS) au taux de la dette / dette initiale", "rapport"]]
    d.table(["Grandeur", "Formule", "Source"], FM, caption="Formules du moteur et du rapport", widths=[24, 58, 18], small=True)

    d.h(1, "Annexe C — Tableaux financiers détaillés (montage A)", numbered=False)
    yy = list(range(1, 26))
    rows = [[str(t), fr(A["y"]["prod"][t] / 1e3, 0), fr(A["y"]["produits"][t] / 1e6, 3), fr((A["y"]["om"][t] + A["y"]["assur"][t] + A["y"]["rempl"][t]) / 1e6, 3), fr(A["y"]["ebitda"][t] / 1e6, 3),
             fr(-A["y"]["dot"][t] / 1e6, 3), fr(-(A["y"]["interets"][t] + A["y"]["int_tva"][t]) / 1e6, 3), fr(A["y"]["rai"][t] / 1e6, 3), fr(A["y"]["is_paye"][t] / 1e6, 3), fr(A["y"]["resultat_net"][t] / 1e6, 3)] for t in yy]
    d.table(["An", "Prod. (MWh)", "Produits", "Charges", "EBITDA", "Dotations", "Charges fin.", "Résultat avant impôt", "IS", "Résultat net"], rows, caption="Compte de résultat prévisionnel sur 25 ans (M DH, sauf production)",
            widths=[6, 11, 10, 10, 10, 10, 11, 12, 9, 11], align=["c"] + ["r"] * 9, small=True)
    cum, cumd = np.cumsum(A["y"]["fa"]), np.cumsum([f * df for f, df in zip(A["y"]["fcff"], A["y"]["df"])])
    rows = [[str(t), fr(A["y"]["cfads"][t] / 1e6, 3), fr(-A["y"]["service"][t] / 1e6, 3), fr(A["y"]["dscr"][t], 2) if A["y"]["dscr"][t] else "—", fr(A["y"]["fa"][t] / 1e6, 3), fr(cum[t] / 1e6, 3),
             fr(A["y"]["fcff"][t] / 1e6, 3), fr(cumd[t] / 1e6, 3)] for t in range(0, 26)]
    d.table(["An", "CFADS", "Service dette", "DSCR", "FCFE", "FCFE cumulé", "FCFF", "FCFF actualisé cumulé"], rows, caption="Flux de trésorerie sur 25 ans, années 0 à 25 (M DH)",
            widths=[7, 13, 14, 9, 13, 15, 13, 16], align=["c"] + ["r"] * 7, small=True)

    d.h(1, "Annexe D — Tableaux d’amortissement", numbered=False)
    hd = ["Année", "Capital début", "Intérêts", "Remboursement", "Service", "Capital fin", "CFADS", "DSCR"]
    for lbl, s_, n_ in [("Montage B · SPV (75 %, 5,0 %, 15 ans)", B, 15), ("Montage C · prêt vert (75 %, 3,5 %, 12 ans ; aide non accordée)", C, 12), ("Montage A recalibré (75 %, 4,65 %, 12 ans)", AR, 12)]:
        d.table(hd, amort_rows(s_, range(1, n_ + 1)), caption=f"Tableau d’amortissement : {lbl} (M DH)", widths=[9, 14, 12, 15, 12, 13, 12, 10], align=["c"] + ["r"] * 7, small=True)

    d.h(1, "Annexe E — Résultats des simulations", numbered=False)
    rows = []
    for k, lbl in [("central", "Plan central (référence)"), ("prudent", "Plan prudent"), ("central_sans_correlation", "Central sans corrélation"), ("application", "Plan de l’application (uniformes)")]:
        v = PL[k]
        rows.append([lbl, fr(v["stats"]["van"]["p5"] / 1e6, 2), fr(v["stats"]["van"]["p50"] / 1e6, 2), fr(v["stats"]["van"]["p95"] / 1e6, 2), pc(v["p_van_neg"], 1), pc(v["p_dscr_lt_1"], 0), pc(v["p_dscr_lt_120"], 0)])
    d.table(["Plan de tirage (montage A)", "VAN P5", "VAN P50", "VAN P95", "P(VAN < 0)", "P(DSCR < 1,00x)", "P(DSCR < 1,20x)"], rows, caption="Variantes de la simulation (10 000 tirages chacune, M DH)", widths=[28, 11, 11, 11, 13, 13, 13], align=["l"] + ["r"] * 6, small=True)
    sp = MCA["spearman_vanAct"]
    d.table(["Variable", "Spearman avec la VAN actionnaire", "Spearman avec le DSCR minimum"], [[{"chocp": "Production", "choct": "Tarif", "chocc": "CAPEX", "choci": "Taux", "chocom": "O&M"}[k], fr(v, 2), fr(MCA["spearman_dscr"][k], 2)] for k, v in sp.items()],
            caption="Corrélations de rang (plan central, montage A)", widths=[30, 35, 35], align=["l", "r", "r"], small=True)
    fr_ = R["pareto"]["front"]
    d.table(["Quotité", "Maturité", "TRI actionnaire", "DSCR minimum"], [[pc(p["q"], 0), f"{p['m']} ans", pc(p["triAct"], 1), x2(p["dscr"])] for p in fr_], caption="Points du front de Pareto (montage A)", widths=[25, 25, 25, 25], align=["c", "c", "r", "r"], small=True)

    d.h(1, "Annexe F — Registre des risques détaillé", numbered=False)
    d.table(["N°", "Famille", "Risque", "Mesure quantitative du modèle"], [[r["id"], r["categorie"], r["risque"], r["lien"]] for r in risques.lignes()], caption="Registre des risques : lien avec le modèle", widths=[6, 22, 40, 32], small=True)

    d.h(1, "Annexe G — Documentation technique", numbered=False)
    d.p("**Arborescence de l’application** (non modifiée) : `index.html`, `dist/site.html`, `src/*.html` (fragments), `assets/css/style.css`, `assets/js/01-data.js` à `06-diag.js`, `build.py`, `test.mjs`. "
        "**Livrables** : dossier `livrables/`, dont `_build/` contient les scripts qui reproduisent chaque chiffre.")
    d.table(["Script", "Rôle"], [["jsengine.mjs / jsengine.py", "Exécute le moteur de l’application tel quel (lecture seule) et renvoie ses résultats à Python"], ["pyengine.py", "Ré-implémentation Python du modèle, pour les séries intermédiaires et la validation"],
                                 ["validate.py", "Validation croisée : 8 cas nommés, 400 configurations aléatoires, recalcul indépendant, identités comptables, anomalies"], ["data.py", "Calcule tous les chiffres (indicateurs, sensibilités, grille de structures, ESG)"],
                                 ["mc.py, extra.py", "Simulation de Monte Carlo de 10 000 tirages ; analyse du montage recalibré"], ["charts_a.py, charts_b.py, diagrams.py", "Génèrent les 53 figures (PNG 200 dpi et SVG)"],
                                 ["screens.mjs", "Captures authentiques de l’application (Playwright)"], ["report_build.py, deck_build.py", "Assemblent le rapport (Word, PDF) et la présentation (PowerPoint, PDF)"]],
            caption="Scripts de reproduction", widths=[32, 68], small=True)
    d.p("**Environnement** : Windows 11, Python 3.11, Node.js 22, Chromium 156 (Playwright), python-docx 1.2, python-pptx 1.0, matplotlib 3.11, NumPy 2.4, SciPy 1.17. "
        "**Reproductibilité** : graine 20261213 pour tout tirage aléatoire ; tout chiffre du rapport provient de `out/results.json`, produit par ces scripts.")
    d.h(1, "Annexe H — Guide d’utilisation de l’application", numbered=False)
    d.ol(["**Prérequis** : un navigateur récent ; Python 3 uniquement pour reconstruire le site. Une connexion Internet n’est nécessaire que pour les polices.",
          "**Lancement** : ouvrir `index.html` (ou `dist/site.html`) ; ou, pour éviter les restrictions du protocole `file://`, exécuter `python -m http.server 8000` à la racine puis ouvrir `http://localhost:8000`.",
          "**Reconstruction** : `python build.py` régénère `index.html` et `dist/site.html` depuis `src/` et `assets/`.",
          "**Navigation** : onglets du bas, icônes de la barre latérale (écrans larges), sommaire ; flèches du clavier pour passer d’une section à l’autre.",
          "**Hypothèses** : section 03 ; chaque ligne porte son statut (Réel, Hypothèse, Fictif, À vérifier).",
          "**Configuration du projet** : curseurs « Projet » du tableau de bord (puissance, productible, PR, CAPEX, consommation, tarif).",
          "**Configuration du financement** : choisir A, B ou C ; ajuster quotité, taux, maturité et covenant saisi.",
          "**Résultats** : lire le verdict (bande du DSCR), les huit indicateurs et la pastille de la barre du haut ; les graphiques se recalculent à chaque mouvement.",
          "**Stress test** : curseurs de choc ; le verdict devient « Choc imposé » ; remettre les curseurs à zéro pour revenir à la base.",
          "**Simulation** : bouton « Lancer la simulation » (2 000 tirages, non reproductible).",
          "**Comparaison et export** : section Comparaison ; « Copier le tableau » place les valeurs dans le presse-papiers ; la fiche du diagnostic s’imprime depuis le navigateur.",
          "**Erreurs fréquentes** : TRI affiché à 0 % sans racine (A2) ; DSCR du montage B très bas (année 13) ; polices différentes hors connexion.",
          "**Limites** : production au P50, pas de construction, pas de valeur résiduelle (chapitre 6)."])

    d.h(1, "Annexe I — Bibliographie (APA 7) et webographie", numbered=False)
    bib = [
        "Bank of Africa. (s. d.). *Tatwir Croissance Verte — Maroc PME*. https://www.bankofafrica.ma/en/entreprises/financement/tatwir-croissance-verte-maroc-pme",
        "Bladi.net. (s. d.). *Le Maroc visait 52 % d’énergies renouvelables en 2030, il pourrait y arriver dès 2028*. https://www.bladi.net/maroc-visait-energies-renouvelables-pourrait-arriver,123242.html",
        "BERD. (s. d.). *GEFF Maroc III : Grant support* et *Eligibility criteria*. https://ebrdgeff.com/morocco-geff-3/grant-support/ et https://ebrdgeff.com/morocco-geff-3/eligibility-criteria/",
        "Climate Action Tracker. (s. d.). *Morocco : policies and action*. https://climateactiontracker.org/countries/morocco/policies-action",
        "Climate Analytics. (s. d.). *1.5 °C national pathways explorer : Morocco, power sector*. https://1p5ndc-pathways.climateanalytics.org/countries/morocco/sectors/power",
        "Commission européenne, Centre commun de recherche. (2026). *PVGIS 5.3, base de rayonnement SARAH3* [Outil en ligne]. https://re.jrc.ec.europa.eu/pvg_tools/",
        "Crédit Agricole du Maroc. (s. d.). *Programme ISTIDAMA*. https://www.creditagricole.ma/fr/programme-istidama",
        "Gatti, S. (2018). *Project finance in theory and practice* (3e éd.). Academic Press.",
        "IRENA. (2025). *Renewable power generation costs in 2024*. International Renewable Energy Agency. https://www.irena.org/Publications/2025/Jun/Renewable-Power-Generation-Costs-in-2024",
        "Le360. (2026). *Énergies renouvelables : la capacité installée du Maroc plus que doublée en dix ans*. https://fr.le360.ma/economie/energies-renouvelables-la-capacite-installee-du-maroc-plus-que-doublee-en-dix-ans_UHWZSD4XL5F2JBOIIVAO57WC6U/",
        "Ledesk. (s. d.). *Autoproduction d’électricité : les détails du décret qui fixe enfin les règles du jeu*. https://ledesk.ma/enclair/autoproduction-delectricite-les-details-du-decret-qui-fixe-enfin-les-regles-du-jeu/",
        "Le Matin. (s. d.). *L’éolien renforce la souveraineté énergétique du Maroc*. https://lematin.ma/economie/leolien-renforce-la-souverainete-energetique-du-maroc/322522",
        "LowCarbonPower. (2026). *Morocco : electricity mix and carbon intensity*. https://www.lowcarbonpower.org/region/Morocco",
        "Medias24. (2026, 18 mars). *Électricité : après trois ans d’attente, le Maroc débloque enfin l’autoproduction*. https://medias24.com/2026/03/18/electricite-apres-trois-ans-dattente-le-maroc-debloque-enfin-lautoproduction-1645705/",
        "Mokawala. (2026). *PACT’Décarbonation / Eau* [dernière vérification indiquée : 24 septembre 2026]. https://mokawala.ma/programmes/pact-decarbonation-eau/",
        "Myers, S. C. (1974). Interactions of corporate financing and investment decisions : Implications for capital budgeting. *The Journal of Finance, 29*(1), 1-25.",
        "National Renewable Energy Laboratory. (2024). *An updated life cycle assessment of utility-scale solar photovoltaic systems installed in the United States* (OSTI 2331420). https://www.osti.gov/biblio/2331420",
        "Royaume du Maroc. (2023). *Dahir n° 1-23-21 du 19 rejeb 1444 (10 février 2023) portant promulgation de la loi n° 82-21 relative à l’autoproduction de l’énergie électrique*. Ministère de la Justice, base Adala. https://adala.justice.gov.ma",
        "Telquel. (2026, 30 mars). *Autoproduction d’électricité : la loi avance, les décrets tardent*. https://telquel.ma/2026/03/30/autoproduction-delectricite-la-loi-avance-mais-les-decrets-manquent_1981344",
        "Yescombe, E. R. (2014). *Principles of project finance* (2e éd.). Academic Press."]
    d.ul(bib)
    d.p("**Références citées par l’application et non consultées dans ce travail** : CA-CIB (2020), *Project Bond Focus – Solar* ; Morningstar DBRS (2026), *Grand Renewable Solar* ; sources du tableau des hypothèses (ONEE, ANRE, CGI 2026, Bank Al-Maghrib), consultées par l’équipe le 14 octobre 2026. "
        "Les pages officielles de Maroc PME (marocpme.gov.ma) n’ont pas pu être lues par les outils utilisés. Les références de manuel (Myers, Gatti, Yescombe) fondent les concepts ; aucun chiffre du rapport n’en dépend.")
    d.p("**Webographie** : l’ensemble des liens ci-dessus a été consulté le 13 décembre 2026, à l’exception des références de manuel.")

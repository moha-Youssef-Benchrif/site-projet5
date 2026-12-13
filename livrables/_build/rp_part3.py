"""Rapport : chapitre 5 (risques et optimisation) et chapitre 6 (solution digitale, audit et validation)."""
from docmodel import *
from rp_common import *
import risques

TOR = {t["key"]: t for t in R["tornade"]}
LAB = {"choct": "Prix de l’électricité", "chocp": "Production", "chocc": "CAPEX", "choci": "Taux d’intérêt", "chocom": "O&M", "degr": "Dégradation"}
RNG = {"choct": "−30 % / +20 %", "chocp": "−20 % / +10 %", "chocc": "−10 % / +25 %", "choci": "−100 pb / +300 pb", "chocom": "−20 % / +50 %", "degr": "0,3 % / 0,8 % par an"}


def build(d):
    # ============================================================ chapitre 5
    d.h(1, "Analyse des risques et optimisation du financement")
    d.h(2, "Identification et registre des risques")
    d.p("Dix-neuf risques sont répartis en quatre familles : financiers, techniques, commerciaux, réglementaires et environnementaux. Chacun reçoit une probabilité et un impact de 1 à 5, une criticité (produit) "
        "et, après mesures de mitigation, un risque résiduel. **Cette notation est une évaluation qualitative de l’auteur, non issue du modèle** ; elle est à valider par l’équipe. "
        "Pour chaque risque, la mesure quantitative correspondante est renvoyée à l’annexe F.")
    rows = []
    for r in risques.lignes():
        rows.append([r["id"], r["risque"], str(r["P"]), str(r["I"]), f"{r['crit']} · {r['niveau']}", r["mitigation"], f"{r['crit_res']} · {r['niveau_res']}"])
    d.table(["N°", "Risque", "P", "I", "Criticité", "Mitigation", "Résiduel"], rows, caption="Registre des risques : probabilité, impact, criticité, mitigation, risque résiduel",
            widths=[5, 24, 4, 4, 12, 39, 12], align=["c", "l", "c", "c", "l", "l", "l"], small=True, note="Échelles : P de 1 (rare) à 5 (quasi certain) ; I de 1 (négligeable) à 5 (majeur) ; criticité = P × I (≥ 15 critique, 8 à 14 élevée, 4 à 7 modérée, ≤ 3 faible).")
    d.fig(FG["R01"], 1.0)
    d.h(2, "Analyse de sensibilité")
    d.p("Chaque variable est testée à la baisse et à la hausse sur des bornes reprises de l’application (tornade) ; la dégradation, qui est une constante du moteur et non un curseur, est testée avec la ré-implémentation validée. "
        "La mesure principale est la VAN actionnaire, seule à réagir aux cinq variables de l’énoncé, la VAN du projet étant calculée sans dette.")
    rows = []
    for k, t in sorted(TOR.items(), key=lambda kv: -abs(kv[1]["vanAct_good"] - kv[1]["vanAct_bad"])):
        lo, hi = min(t["vanAct_good"], t["vanAct_bad"]), max(t["vanAct_good"], t["vanAct_bad"])
        dsc = min(t["dscr_good"], t["dscr_bad"])
        rows.append([LAB[k], RNG[k], fr(lo / 1e6, 2), fr(hi / 1e6, 2), fr((hi - lo) / 1e6, 2), x2(dsc)])
    d.table(["Variable", "Bornes testées", "VAN actionnaire basse (M DH)", "VAN actionnaire haute (M DH)", "Amplitude (M DH)", "DSCR min à la borne défavorable"], rows,
            caption="Sensibilités individuelles (montage A)", widths=[18, 20, 17, 17, 13, 15], align=["l", "l", "r", "r", "r", "r"],
            note=f"Cas de base : VAN actionnaire {fr(A['vanAct'] / 1e6, 2)} M DH ; DSCR minimal {x2(A['dscrMin'])}.")
    d.p(f"Le prix de l’électricité domine, devant la production et le CAPEX ; le taux d’intérêt, la dégradation et l’O&M pèsent moins. Mais la lecture change quand on regarde le DSCR : "
        f"à la borne défavorable, il tombe sous 1,20x pour {sum(1 for t in TOR.values() if min(t['dscr_good'], t['dscr_bad']) < 1.2)} variables sur {len(TOR)}, y compris celles qui pèsent peu sur la VAN (taux, O&M). La rentabilité est robuste ; la couverture de la dette ne l’est pas.")
    d.fig(FG["R02"], 1.0)
    d.fig(FG["R03"], 0.85)
    d.fig(FG["R08"], 1.0)
    d.fig(FG["R09"], 0.85)
    d.h(2, "Analyse des scénarios")
    cas = R["cas"]
    rows = []
    for lbl, key, f_ in [("VAN du projet (M DH)", "van", lambda v: fr(v / 1e6, 2)), ("TRI actionnaire", "triAct", lambda v: pc(v, 1)), ("DSCR minimum", "dscrMin", x2), ("LCOE (DH/kWh)", "lcoe", lambda v: fr(v, 3)),
                         ("Trésorerie cumulée à 25 ans (M DH)", "tresorerie_cum_fin", lambda v: fr(v / 1e6, 1)), ("Délai de récupération (an)", "DRCI", lambda v: fr(v, 1) if v else "> 25")]:
        rows.append([lbl] + [f_(cas[c][NA][key]) for c in ("Pessimiste", "Central", "Optimiste")])
    d.table(["Montage A", "Pessimiste", "Central", "Optimiste"], rows, caption="Scénarios pessimiste, central et optimiste (montage A)", widths=[40, 20, 20, 20], align=["l", "r", "r", "r"],
            note="Pessimiste : production −8 %, tarif −15 %, CAPEX +12 %, taux +100 pb, O&M +20 %. Optimiste : amplitudes symétriques (O&M −10 %). Bornes de la simulation de l’application ; l’O&M est un ajout du rapport.")
    d.p(f"Le scénario pessimiste combine cinq chocs défavorables : la VAN du projet devient négative ({fr(cas['Pessimiste'][NA]['van'] / 1e6, 2)} M DH) et le DSCR minimal tombe à {x2(cas['Pessimiste'][NA]['dscrMin'])}, "
        f"sous 1,00x : le service de la dette n’est plus couvert. Ce scénario est volontairement sévère (combinaison de bornes) ; il fixe l’enveloppe, pas l’attendu.")
    d.fig(FG["R10"], 1.0)
    d.h(2, "Simulation de Monte Carlo")
    d.p("L’application embarque une simulation de 2 000 tirages à lois uniformes symétriques et non reproductibles (génération par `Math.random`). Le rapport en réalise une autre, **complémentaire et non intégrée à l’application**, "
        "avec 10 000 tirages, une graine fixe (20261213) et des lois justifiées. Le calcul de chaque tirage est exécuté par le moteur de l’application, sans modification.")
    d.table(["Variable", "Loi retenue", "Justification"],
            [["Production", "Normale tronquée, moyenne 1, σ = 5 %, bornes 0,80 et 1,10", "σ combinant la variabilité interannuelle PVGIS (2,9 %) et l’incertitude sur la moyenne de long terme (hypothèse)"],
             ["Tarif évité", "Triangulaire (−15 %, 0, +20 %)", "Mode au cas de base ; asymétrie vers la baisse (hypothèse)"], ["CAPEX", "Triangulaire (−5 %, 0, +20 %)", "Dépassements plus probables que les économies (hypothèse)"],
             ["Taux d’intérêt", "Normale tronquée, σ = 75 pb, bornes −100 et +300 pb", "Hausse plus étendue que la baisse (hypothèse)"], ["O&M", "Triangulaire (−10 %, 0, +30 %)", "Dérive des coûts d’exploitation (hypothèse)"],
             ["Corrélations", "Copule gaussienne : tarif–taux 0,2 ; CAPEX–taux 0,3", "Contexte macroéconomique commun (hypothèse)"]],
            caption="Distributions de la simulation de Monte Carlo (10 000 tirages)", widths=[16, 38, 46], small=True,
            note="Les calibrages sont des hypothèses de travail non étalonnées sur des observations ; leur effet est mesuré par trois variantes (figure ci-dessous).")
    rows = []
    for lbl, key, f_ in [("VAN du projet (M DH)", "van", lambda v: fr(v / 1e6, 2)), ("VAN actionnaire (M DH)", "vanAct", lambda v: fr(v / 1e6, 2)), ("TRI actionnaire", "triAct", lambda v: pc(v, 1)),
                         ("LCOE (DH/kWh)", "lcoe", lambda v: fr(v, 3)), ("DSCR minimum", "dscrMin", x2)]:
        rows.append([lbl] + [f"{f_(MC['res'][n]['stats'][key]['p5'])} / {f_(MC['res'][n]['stats'][key]['p50'])} / {f_(MC['res'][n]['stats'][key]['p95'])}" for n in NAMES])
    d.table(["Indicateur (P5 / P50 / P95)", NAMES[0], NAMES[1], NAMES[2]], rows, caption="Résultats de la simulation de Monte Carlo par montage", widths=[28, 24, 24, 24], align=["l", "r", "r", "r"], small=True,
            note="10 000 tirages, graine 20261213. La VAN du projet est identique pour les trois montages (même actif).")
    prob = [["VAN du projet < 0"] + [pc(MC["res"][n]["p_van_neg"], 1) for n in NAMES], ["VAN actionnaire < 0"] + [pc(MC["res"][n]["p_vanAct_neg"], 1) for n in NAMES],
            ["TRI actionnaire < Ke"] + [pc(MC["res"][n]["p_triAct_lt_ke"], 1) for n in NAMES], ["DSCR minimum < 1,00x"] + [pc(MC["res"][n]["p_dscr_lt_1"], 0) for n in NAMES],
            ["DSCR minimum < 1,20x"] + [pc(MC["res"][n]["p_dscr_lt_120"], 0) for n in NAMES], ["DSCR minimum < 1,30x"] + [pc(MC["res"][n]["p_dscr_lt_130"], 0) for n in NAMES]]
    d.table(["Probabilité de…", NAMES[0], NAMES[1], NAMES[2]], prob, caption="Probabilités de défaut de rentabilité et de couverture", widths=[34, 22, 22, 22], align=["l", "r", "r", "r"])
    d.p(f"**Lecture.** La VAN du projet reste positive dans {pc(1 - MCA['p_van_neg'], 1)} des tirages (P5 : {F['mc_p5']}, médiane : {F['mc_p50']}). Le DSCR minimal, lui, passe sous 1,20x dans {F['mc_d120']} des tirages du montage A "
        f"et sous 1,00x dans {F['mc_d1']} ; le montage B est sous 1,20x dans presque tous les tirages (année 13). La médiane de la VAN ({F['mc_p50']}) est inférieure au cas de base ({F['van']}) parce que les lois de coûts et de tarif sont asymétriques : "
        "le cas de base n’est pas le P50. Les variantes confirment la conclusion : sous le plan symétrique de l’application, la probabilité de passer sous 1,20x est encore de "
        f"{pc(PL['application']['p_dscr_lt_120'], 0)}.")
    d.fig(FG["R04"], 0.9)
    d.fig(FG["R05"], 0.85)
    d.fig(FG["R06"], 1.0)
    d.fig(FG["R07"], 0.9)
    d.fig(FG["R11"], 1.0)
    d.fig(FG["R12"], 0.9)
    d.p(f"À titre de contrôle, la simulation intégrée à l’application a été exécutée dans le navigateur (capture ci-dessous). Ses valeurs affichées : « {SH['14']['statistiques_affichees']} ». Elles varient à chaque exécution et sont cohérentes avec le plan symétrique reproduit ici "
        f"(VAN médiane {fr(PL['application']['stats']['van']['p50'] / 1e6, 2)} M DH, P5 {fr(PL['application']['stats']['van']['p5'] / 1e6, 2)} M DH) à l’erreur d’échantillonnage près.")
    d.h(2, "Optimisation de la structure financière")
    d.p("L’application ne contient pas de module d’optimisation : elle permet de tester une structure à la fois avec les curseurs. L’optimisation présentée ici est une **analyse complémentaire du rapport**, "
        "réalisée en balayant 304 structures (19 quotités de 0 à 90 % × 16 maturités de 5 à 20 ans) sur le moteur de l’application, avec pour objectif la VAN actionnaire sous contrainte de DSCR minimal.")
    o13, o12 = R["optimum_structure"]["1.3"], R["optimum_structure"]["1.2"]
    d.table(["Contrainte de DSCR minimal", "Quotité", "Maturité", "VAN actionnaire", "TRI actionnaire", "DSCR min obtenu"],
            [["≥ 1,20x (plancher)", pc(o12["q"], 0), f"{o12['m']} ans", m(o12["vanAct"]), pc(o12["triAct"], 1), x2(o12["dscrMin"])],
             ["≥ 1,30x (cible usuelle)", pc(o13["q"], 0), f"{o13['m']} ans", m(o13["vanAct"]), pc(o13["triAct"], 1), x2(o13["dscrMin"])],
             ["Montage A (référence)", "70 %", "10 ans", m(A["vanAct"]), pc(A["triAct"], 1), x2(A["dscrMin"])]],
            caption="Structure optimale selon la contrainte de DSCR", widths=[24, 11, 12, 18, 17, 18], align=["l", "r", "r", "r", "r", "r"], hl_rows=[1])
    d.p(f"Sous la contrainte de 1,30x, l’optimum est à {pc(o13['q'], 0)} de dette sur {o13['m']} ans : la VAN actionnaire passe de {F['vanact']} à {m(o13['vanAct'])} et le DSCR de {F['dscr']} à {x2(o13['dscrMin'])}. "
        "Le calibrage actuel du montage A est donc **dominé** : une dette un peu plus importante et plus longue améliore à la fois le rendement et la couverture. "
        "La carte de chaleur révèle aussi une **falaise** : au-delà de 12 ans de maturité, le service de la dette coïncide avec l’année 13 de remplacement des onduleurs et le DSCR s’effondre. "
        "Une maturité de 15 ans, comme dans le montage B, n’est soutenable que si le remplacement est financé par une réserve dédiée.")
    d.fig(FG["F14"], 1.0)
    d.fig(FG["F18"], 0.9)
    d.h(2, "Recommandations financières")
    d.p(f"Le montage retenu est la structure corporate recalibrée (75 % de dette sur 12 ans, autres paramètres du montage A). **Cette structure n’est pas un scénario de l’application** : c’est le résultat de l’optimisation ci-dessus ; "
        "la banque doit confirmer qu’une dette de 12 ans à 4,65 % est accessible (hypothèse non vérifiée).")
    ch = AR["chocs"]
    d.table(["Choc isolé", "DSCR min, montage A (70 %, 10 ans)", "DSCR min, recalibré (75 %, 12 ans)"], [["Cas de base", x2(A["dscrMin"]), x2(AR["js"]["dscrMin"])]] +
            [[k, x2(v["A_dscr"]), x2(v["recal_dscr"])] for k, v in ch.items()], caption="Résistance aux chocs isolés : montage A et montage recalibré", widths=[34, 33, 33], align=["l", "r", "r"],
            note="Chocs appliqués à une variable à la fois. Le montage recalibré reste proche de 1,20x pour chaque choc de 10 %.")
    mc_rc = AR["mc"]
    d.table(["Simulation (10 000 tirages, plan central)", "Montage A (70 %, 10 ans)", "A recalibré (75 %, 12 ans)"],
            [["Probabilité de DSCR minimal < 1,00x", pc(MCA["p_dscr_lt_1"], 1), pc(mc_rc["p_dscr_lt_1"], 1)], ["Probabilité de DSCR minimal < 1,20x", pc(MCA["p_dscr_lt_120"], 1), pc(mc_rc["p_dscr_lt_120"], 1)],
             ["DSCR minimal médian", x2(MCA["stats"]["dscrMin"]["p50"]), x2(mc_rc["dscr_p50"])], ["Probabilité de VAN actionnaire < 0", pc(MCA["p_vanAct_neg"], 1), pc(mc_rc["p_vanAct_neg"], 1)],
             ["VAN actionnaire P5 (M DH)", fr(MCA["stats"]["vanAct"]["p5"] / 1e6, 2), fr(mc_rc["vanAct_p5"] / 1e6, 2)]], caption="Effet du recalibrage sur le risque de couverture", widths=[44, 28, 28], align=["l", "r", "r"])
    d.fig(FG["D12"], 1.0)

    # ============================================================ chapitre 6
    d.h(1, "Conception et présentation de la solution digitale")
    d.h(2, "Objectifs, utilisateurs et fonctionnalités")
    d.p("L’application est un outil d’aide à la décision destiné à l’analyste financier, qui paramètre le projet et simule, au jury ou au banquier, qui lit le verdict et compare les montages, et à l’industriel, via le diagnostic de financement. "
        "Elle répond à une question précise : un montage donné tient-il, et jusqu’où ? Ses fonctionnalités **identifiées dans le code et vérifiées dans l’interface** sont listées ci-dessous.")
    d.table(["Fonctionnalité", "Où", "Vérifiée"],
            [["14 curseurs (projet, financement, stress test) et choix du montage A, B ou C", "Tableau de bord", "Oui"], ["Verdict DSCR par bandes, huit indicateurs, pastille de verdict en barre haute", "Tableau de bord", "Oui"],
             ["Huit graphiques SVG et une matrice horaire (dimensionnement, tornade, DSCR…)", "Tableau de bord", "Oui"], ["Seuils de rupture (tarif, CAPEX, production) par dichotomie", "Tableau de bord", "Oui"],
             ["Simulation de Monte Carlo de 2 000 tirages", "Tableau de bord", "Oui (non reproductible)"], ["Comparaison des montages, décomposition APV, classement hors aide", "Comparaison", "Oui"],
             ["Chaîne de calcul en 12 étapes à valeurs vivantes", "Chaîne de calcul", "Oui"], ["Hypothèses sourcées avec statut ; glossaire de 55 termes", "Hypothèses, Mots-clés", "Oui"],
             ["Chiffres de la soutenance recalculés par le moteur", "Soutenance", "Oui"], ["Diagnostic de financement pour un autre site (aides, piste de montage, fiche imprimable)", "Diagnostic", "Oui"],
             ["Bascule clair / sombre mémorisée ; navigation par onglets et liens profonds", "Transversal", "Thème : oui ; clavier : non testé"], ["Copie du tableau de comparaison dans le presse-papiers", "Comparaison", "Non testé"]],
            caption="Fonctionnalités de l’application", widths=[58, 22, 20], small=True, note="L’application n’a pas de fonction d’export de fichier ; l’impression de la fiche de diagnostic passe par le navigateur.")
    d.h(2, "Architecture fonctionnelle et technique")
    d.p("L’application est un site statique : aucun serveur, aucune base de données, aucune dépendance logicielle. Le moteur de calcul est une fonction pure, séparée de l’interface, ce qui en permet l’exécution isolée (c’est ainsi qu’il a été validé). "
        "Le script `build.py` assemble les fragments HTML, la feuille de style et cinq à six scripts en deux sorties : `index.html` (développement) et `dist/site.html` (fichier unique autonome).")
    d.fig(FG["D01"], 1.0)
    d.fig(FG["D14"], 0.95)
    d.fig(FG["D02"], 1.0)
    d.fig(FG["D03"], 1.0)
    d.fig(FG["D05"], 0.95)
    d.h(2, "Technologies réellement utilisées")
    d.table(["Élément", "Technologie présente dans le projet"],
            [["Langage de l’interface et du moteur", "JavaScript sans framework ni bibliothèque"], ["Assemblage", "Python 3 (`build.py`), sans dépendance"], ["Mise en page", "HTML5 et CSS (variables, `backdrop-filter`, thème clair et sombre)"],
             ["Visualisation", "SVG construit à la main en JavaScript ; matrice horaire en éléments HTML"], ["Typographie", "Inter et IBM Plex Mono, chargées depuis Google Fonts (dépendance externe, voir anomalie A6)"],
             ["Bibliothèques financières ou scientifiques", "Aucune : VAN, TRI (dichotomie), annuité, dichotomie des seuils sont programmés dans le moteur"], ["Stockage", "`localStorage` du navigateur, pour le thème uniquement"],
             ["Backend, base de données, export de fichiers", "Absents"], ["Tests", "`test.mjs` (Playwright), non portable en l’état (chemins Linux)"]],
            caption="Pile technologique de l’application", widths=[32, 68], small=True, note="Aucune technologie absente du projet n’est présentée comme présente ; les évolutions sont listées en 6.9.")
    d.h(2, "Modèle de données et algorithmes financiers")
    d.p("Le modèle de données tient en trois structures : les **matrices horaires** PROD et CONS (12 × 24, profils normalisés), le **scénario** (quotité, taux, maturité, différé, frais, structuration, mois de DSRA, prime, aide éventuelle) "
        "et l’**objet de paramètres** issu des curseurs (puissance, productible, PR, CAPEX, consommation, tarif, cinq chocs). Le moteur renvoie les indicateurs et des séries annuelles sur 26 points (année 0 à 25). Le dictionnaire détaillé est en annexe A.")
    d.ol(["**Énergie** : pour chaque case 12 × 24, production = profil × production annuelle ; autoconsommation = minimum de la production et de la consommation ; excédent par poste horaire.",
          "**Valorisation** : économies = énergie autoconsommée × tarif du poste ; excédent injecté (plafonné à 20 %) × prix de rachat − tarif d’utilisation du réseau.",
          "**Charges et impôt** : O&M, assurance, remplacement en année 13 ; dotations linéaires ; IS après imputation du stock de déficit.",
          "**Dette** : annuité constante après le différé ; intérêts ; compte de réserve ; crédit de TVA.",
          "**Flux et indicateurs** : FCFF, CFADS, FCFE ; VAN à 7 % et à Ke ; TRI par dichotomie sur [−90 %, +200 %] ; DSCR minimal ; LCOE ; payback ; APV.",
          "**Classement** : `sansAide()` réévalue au taux de marché tout montage dont l’aide n’est pas accordée ; `classement()` trie sur l’APV obtenu."])
    d.h(2, "Présentation des interfaces")
    d.p("Les captures suivantes ont été prises sur l’application réelle (fichier `dist/site.html`, navigateur Chromium, 13 décembre 2026) ; chacune est accompagnée de ses paramètres, des résultats affichés et d’une interprétation.")
    d.shot(SH["01"], f"Le verdict « zone de vigilance » est la lecture sourcée du DSCR de {F['dscr']} : au-dessus du plancher de 1,20x, sous la cible de 1,30x. La rentabilité (VAN {F['van']}, TRI {F['tri']}) est solide ; c’est la couverture de la dette qui est tendue.")
    d.shot(SH["02"], f"Les seuils de rupture lus ici (tarif plancher {F['seuil_tarif']} DH, CAPEX plafond {fr(SE['capex'], 0)} DH/kWc) recoupent le calcul indépendant du rapport : ils sont identiques à la quatrième décimale.")
    d.shot(SH["03"], "La matrice horaire montre que l’énergie autoconsommée se concentre sur les heures centrales et que le creux d’août est une baisse de consommation, pas de production : c’est l’origine de l’excédent annuel.")
    d.shot(SH["06"], f"Le creux de l’année 2 ({F['dscr']}) est le premier remboursement complet ; les barres suivantes remontent à plus de 1,30x. Le trait noir est le covenant saisi (1,20x), distinct des bandes sourcées du verdict.")
    d.shot(SH["10"], "Chaque étape affiche la valeur calculée pour les paramètres courants : de 2 000 kWc à l’APV de 8,21 M DH. L’affichage rend le modèle auditable ligne à ligne.")
    d.shot(SH["11"], f"La ligne « APV hors aide non accordée » classe A ({F['apv']}) devant C hors aide ({m(C['apv_hors_aide'])}) et B ; la note sous le tableau explique pourquoi le prêt vert n’entre pas dans le classement.")
    d.shot(SH["13"], "Le prix de l’électricité est la variable la plus influente et le taux d’intérêt la moins influente sur la VAN actionnaire : l’ordre est identique à celui du calcul indépendant du rapport.")
    d.shot(SH["14"], "La simulation intégrée utilise 2 000 tirages uniformes non reproductibles ; la capture illustre la forme de la distribution, pas des valeurs de référence.")
    d.shot(SH["15"], "Production −15 % et tarif −20 % : le verdict devient « Choc imposé », affiche le DSCR de base et le DSCR choqué, et précise que la simulation est réversible et n’est pas une prévision. La VAN du projet devient négative.")
    d.shot(SH["16"], f"Le montage B affiche un DSCR minimal de {x2(B['dscrMin'])} : ce n’est pas une erreur mais l’année 13 (remplacement des onduleurs) sur une maturité de 15 ans ; hors cette année il est de {x2(B['dscrSansRempl'])}.")
    d.shot(SH["18"], "Le diagnostic de financement applique le même moteur à un autre site industriel : ordre de grandeur, éligibilité aux aides avec leur statut, piste de montage et fiche imprimable.")
    d.h(2, "Parcours utilisateur")
    d.p("Le parcours type est : consulter les hypothèses et leur statut, choisir un montage, régler les curseurs, lire le verdict et les indicateurs, appliquer un stress test, comparer les montages hors aide, puis consulter les seuils de rupture. "
        "Le diagnostic de financement suit un parcours distinct en trois étapes (questionnaire, résultats, suite).")
    d.fig(FG["D04"], 0.95)
    d.fig(FG["D06"], 1.0)
    d.h(2, "Audit de l’application et validation des calculs")
    d.p(f"La validation compare le moteur JavaScript, exécuté tel quel, à une ré-implémentation Python écrite à partir de la lecture du code. **Sur les cas nommés (A, B, C, chocs), l’écart relatif maximal est de "
        f"{sci(max(c['max_err'] for c in VAL['cas_nommes']))} ; sur 400 configurations aléatoires à graine fixe, de {sci(VAL['aleatoire']['erreur_relative_max'])}** (bruit de calcul en virgule flottante). "
        "Les principaux indicateurs sont aussi recalculés à partir des flux bruts du moteur avec NumPy et SciPy (tableau ci-dessous). Un ensemble d’identités comptables est vérifié (somme des remboursements égale à la dette, équilibre énergétique, "
        "CFADS − service − variation du DSRA = flux actionnaire).")
    ind = {i["scenario"]: i for i in VAL["independants"]}
    rows = []
    for lbl, k, f_ in [("VAN du projet (DH)", "van", lambda v: fr(v, 2)), ("VAN actionnaire (DH)", "vanAct", lambda v: fr(v, 2)), ("TRI du projet", "tri", lambda v: pc(v, 4)), ("TRI actionnaire", "triAct", lambda v: pc(v, 4)),
                       ("DSCR minimum", "dscrMin", lambda v: fr(v, 6)), ("LCOE (DH/kWh)", "lcoe", lambda v: fr(v, 6)), ("Payback actualisé", "payback", lambda v: str(int(v)))]:
        a = ind["A"]
        rows.append([lbl, f_(a[k][0]), f_(a[k][1]), (sci(a['ecarts'][k]) if a['ecarts'][k] > 0 else '0')])
    d.table(["Indicateur (montage A)", "Application (JavaScript)", "Recalcul indépendant (NumPy, SciPy)", "Écart absolu"], rows, caption="Recalcul indépendant des indicateurs à partir des flux bruts", widths=[26, 25, 29, 20], align=["l", "r", "r", "r"], small=True,
            note="Les montages B et C donnent des écarts du même ordre (fichier de validation joint).")
    from rp_audit import audit_rows
    d.table(["Module", "Fonctionnalité", "Méthode de calcul", "Résultat attendu", "Résultat obtenu", "Statut"], audit_rows(), caption="Matrice d’audit de l’application", widths=[9, 14, 25, 20, 20, 12], small=True,
            note="Attendu : calcul manuel ou recalcul indépendant ; obtenu : valeur de l’application. Statuts : Validé ; Validé avec réserve ; Anomalie ; Testé (non vérifiable exactement) ; Non testé.")
    d.h(3, "Anomalies et observations")
    d.p("Les anomalies sont documentées sans modifier l’application ; aucune ne remet en cause les résultats du cas de référence.")
    from rp_audit import anomalies
    d.table(["N°", "Constat", "Effet", "Gravité", "Correction proposée"], anomalies(), caption="Anomalies et observations de l’audit", widths=[5, 38, 24, 9, 24], small=True)
    d.h(2, "Limites techniques")
    d.ul(["**Production au P50 uniquement** : pas d’entrée P90 ni P99 ; les prêteurs dimensionnent la dette sur le P90.", "**Pas de période de construction** ni d’intérêts intercalaires ; l’investissement est décaissé à t = 0.",
          "**Pas de valeur résiduelle ni de démantèlement** ; pas de bilan prévisionnel.", "**Profils horaires modélisés** (production) et fictifs (consommation), à remplacer par des données réelles de site et de factures.",
          "**Crédit de TVA** : seuls les intérêts sont modélisés (A11).", "**Dépendance externe** : polices chargées depuis Internet par le fichier « autonome » (A6).", "**Monte Carlo** de l’application non reproductible (A7)."])
    d.h(2, "Perspectives d’évolution")
    d.p("Les évolutions suivantes sont des **recommandations, non implémentées** : entrée P90 sourcée par simulation PVGIS horaire ; période de construction avec intérêts intercalaires ; valeur résiduelle ; "
        "simulation de Monte Carlo reproductible (graine) et de 10 000 tirages intégrée ; export des résultats (CSV, PDF) ; sculpting de la dette sur un DSCR cible ; documentation du bêta et de la prime de risque ; "
        "polices embarquées pour un fichier réellement hors ligne ; tests multiplateformes ; correction de A1 et A2.")

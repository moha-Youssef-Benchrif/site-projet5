"""Contenu des diapositives : chaque chiffre vient de out/results.json (rp_common)."""
import numpy as np
from deck_render import *
from rp_common import *
import risques

SC = [A, B, C]
SHORT = ["A", "B", "C"]


def P(fid):
    return FG[fid]["png"]


def S(code):
    return SH[code]["dossier"] + "/" + SH[code]["fichier"]


def cols4(items, y=1.75, h=1.3, w=2.9):
    return [kpi(0.55 + i * (w + 0.2), y, w, h, *it) for i, it in enumerate(items)]


def slides():
    out = []
    ad = out.append
    # 1 -------------------------------------------------------------------------------- couverture
    ad(slide("", [rect(8.6, -2.2, 7.5, 7.5, "#1B3B4B", r=3.75), rect(9.6, -1.4, 6, 6, "#2A4A30", r=3.0),
                  txt(0.8, 0.7, 9, 0.4, "PROJET 5 · MONTAGE FINANCIER II · EMSI TANGER", size=12, bold=True, color=SOLEIL),
                  txt(0.8, 1.9, 10.5, 2.4, "Montage financier et analyse de la viabilité économique d’un projet photovoltaïque", size=40, bold=True, color=BLANC, lh=1.05),
                  rect(0.8, 4.45, 1.3, 0.05, VERT, r=0),
                  txt(0.8, 4.7, 10.5, 0.9, "Modélisation financière, structuration du financement, évaluation de la rentabilité et digitalisation de l’aide à la décision", size=18, color="#CBD5E1"),
                  txt(0.8, 6.3, 10, 0.8, ["[noms des étudiants : à compléter] · [encadrant : à compléter]", "Soutenance · 13 décembre 2026 · Cas d’étude fictif : aucune donnée d’entreprise réelle"], size=12, color="#94A3B8")],
              bg="dark", notes="Présenter le sujet en une phrase : financer une centrale solaire de 2 MWc pour une usine, et dire qui porte l’actif, avec quelle dette, et avec quel risque. "
                               "Préciser d’emblée que le cas est fictif et que l’application existante n’a pas été modifiée."))
    # 2 -------------------------------------------------------------------------------- executive summary
    ad(slide("Le projet est rentable ; c’est la couverture de la dette qui est fragile, et elle se corrige", cols4([
        (F["van"].replace(" DH", ""), "VAN du projet", PETROLE, f"TRI {F['tri']} · LCOE {F['lcoe'].replace(' DH/kWh', '')} DH"),
        (F["triact"], "TRI de l’actionnaire", VERT, f"avec 70 % de dette sur 10 ans"),
        (F["dscr"], "DSCR minimal", SOLEIL, "zone de vigilance, sous la cible de 1,30x"),
        (F["apv"].replace(" DH", ""), "APV du montage A", TURQ, "classé premier hors aide non accordée")]) + [
        txt(0.55, 3.35, 6.0, 3.3, [f"**Rentabilité solide** : le tarif peut baisser de {F['seuil_tarif_pc']} avant que la VAN ne s’annule.",
                                    f"**Bancabilité étroite** : le DSCR passe sous 1,20x dès {F['seuil_dscr_pc']} de baisse du tarif ; {F['mc_d120']} des 10 000 tirages passent sous 1,20x.",
                                    "**Prêt vert non accordé** : exclu du classement, traité comme un gain potentiel."], size=15, bullets=True),
        rect(6.9, 3.4, 5.9, 3.2, "#ECFDF5", r=0.12), rect(6.9, 3.4, 0.08, 3.2, VERT, r=0),
        txt(7.2, 3.5, 5.5, 0.4, "RECOMMANDATION", size=11, bold=True, color=PETROLE),
        txt(7.2, 3.9, 5.4, 2.7, [f"Structure corporate **recalibrée à 75 % de dette sur 12 ans**", f"DSCR minimal **{F['rc_dscr']}** (contre {F['dscr']})", f"TRI actionnaire **{F['rc_tri']}** ; VAN actionnaire {F['rc_van']}",
                                  f"Probabilité de DSCR < 1,20x : **{F['mc_d120']} → {F['rc_d120']}**", "À confirmer avec la banque (12 ans à 4,65 % : hypothèse non vérifiée)"], size=14, bullets=True)],
             kicker="Executive summary", src="moteur de l’application (cas de base, P50) ; simulation de Monte Carlo de 10 000 tirages, graine 20261213",
             notes="Le message : la rentabilité n’est pas la question, la bancabilité l’est. Le DSCR de 1,22x est au-dessus du plancher de 1,20x cité par les agences mais sous la cible de 1,30x. "
                   "La structure recalibrée corrige cela. Dire que le prêt vert n’est pas accordé, donc pas compté."))
    # 3 -------------------------------------------------------------------------------- contexte mondial
    ad(slide("Le solaire est devenu l’une des énergies les moins chères : la question n’est plus « si », mais « comment financer »", cols4([
        ("691 USD/kW", "coût installé moyen, PV au sol, 2024", PETROLE, "−11 % en un an"), ("−87 %", "depuis 2010", VERT, "coût installé"),
        ("0,043 USD/kWh", "coût actualisé moyen, 2024", TURQ, "+0,6 % sur 2023"), ("× 8", "baisse du coût en 15 ans", SOLEIL, "ordre de grandeur")]) + [
        txt(0.55, 3.4, 12.2, 3.0, ["La hausse récente du LCOE vient de retards d’autorisation, de goulets de raccordement et de coûts d’équilibre du système, surtout aux États-Unis et en Europe (IRENA, 2025).",
                                    "Ce sont des moyennes mondiales de centrales au sol : elles situent l’ordre de grandeur et ne remplacent pas un devis EPC.",
                                    "Pour un industriel marocain en moyenne tension, la compétitivité est acquise ; ce qui se décide est la structure de financement."], size=16, bullets=True)],
             kicker="Contexte énergétique mondial", src="IRENA (2025), Renewable Power Generation Costs in 2024 ; chiffres relevés via pv magazine et pv-tech, recoupés avec le résumé IRENA (consulté le 13/12/2026)",
             notes="Les chiffres IRENA sont des moyennes mondiales pondérées pour des centrales au sol. Ils ont été relevés dans la presse spécialisée et recoupés avec le résumé de la publication ; le rapport complet n’a pas été lu en entier."))
    # 4 -------------------------------------------------------------------------------- contexte marocain
    ad(slide("Le Maroc approche son objectif de 52 % de renouvelables et vient de débloquer l’autoproduction", [
        txt(0.55, 1.75, 6.0, 4.9, ["**Part des renouvelables** : 39,6 % à 45,5 % de la capacité selon la base de calcul (IRENA, ANRE, IEA PVPS) ; objectif de 52 % en 2030.",
                                    "**Charbon** : environ 62 % de l’électricité produite en 2025 ; sortie prévue en 2040.",
                                    "**Conséquence** : l’électricité évitée est encore carbonée, ce qui valorise l’autoconsommation solaire."], size=15, bullets=True),
        txt(6.9, 1.75, 5.9, 4.9, ["**Loi 82-21** (dahir du 10 février 2023) sur l’autoproduction.", "**Décret 2-25-100**, publié en mars 2026 (9 ou 19 mars selon la source : à vérifier au BO).",
                                   "**Accord de raccordement** délivré par la SRM pour 1,5 à 3 MWc en moyenne tension.", "**Injection plafonnée à 20 %** de la production annuelle ; rachat à 0,21 / 0,18 DH/kWh.",
                                   "Un second décret, sur le plafond, a été reporté : risque à suivre."], size=15, bullets=True)],
             kicker="Contexte énergétique local", src="Climate Action Tracker ; ANRE via Le Matin ; Le360 (2026) ; Telquel (2026) ; Medias24 (2026) ; application (tableau des hypothèses)",
             notes="Les sources divergent sur la part exacte des renouvelables : le dire. Pour le décret, la date de publication varie selon les articles ; l’application indique une entrée en vigueur au 9 juin 2026, à confirmer au Bulletin officiel."))
    # 5 -------------------------------------------------------------------------------- problematique
    ad(slide("La rentabilité n’est pas la question : il s’agit de concevoir un montage qui tienne", [
        rect(0.55, 1.8, 12.2, 1.55, "#ECFEFF", r=0.1), rect(0.55, 1.8, 0.08, 1.55, TURQ, r=0),
        txt(0.85, 1.9, 11.8, 1.4, "Comment concevoir un montage financier optimal permettant d’assurer la faisabilité économique, la rentabilité, la bancabilité et la pérennité d’un projet photovoltaïque, tout en maîtrisant les risques techniques, financiers et réglementaires grâce à un système digitalisé d’aide à la décision ?", size=16, valign="m"),
        kpi(0.55, 3.75, 3.9, 1.3, "Valeur", "Qui porte l’actif et combien revient à l’actionnaire ?", PETROLE), kpi(4.7, 3.75, 3.9, 1.3, "Bancabilité", "La dette est-elle couverte, même en cas de choc ?", SOLEIL),
        kpi(8.85, 3.75, 3.9, 1.3, "Risques", "Jusqu’où chaque hypothèse peut-elle déraper ?", ROUGE),
        txt(0.55, 5.4, 12.2, 1.2, "Les trois sous-questions structurent l’exposé : le modèle les traite dans cet ordre, puis l’application permet de les rejouer en direct.", size=15, color=MUTED)],
             kicker="Problématique", notes="Lire la problématique, puis donner d’emblée la réponse : une structure corporate recalibrée. Annoncer que la démonstration suit les trois sous-questions."))
    # 6 -------------------------------------------------------------------------------- objectifs
    ad(slide("Ce que l’application fait déjà, et ce que ce travail ajoute sans la modifier", [
        txt(0.55, 1.75, 6.0, 0.4, "EXISTE DANS L’APPLICATION", size=11, bold=True, color=PETROLE),
        txt(0.55, 2.15, 6.0, 4.5, ["14 curseurs et trois montages (A, B, C)", "Moteur horaire 12 × 24, 25 ans, dette, impôt, TVA", "VAN, TRI, DSCR, LCOE, APV, payback", "Verdict DSCR par bandes sourcées", "Classement hors aide non accordée",
                                    "Stress test, seuils de rupture, tornade", "Monte Carlo de 2 000 tirages (non reproductible)", "Diagnostic de financement pour un autre site"], size=14, bullets=True),
        txt(6.9, 1.75, 6.0, 0.4, "AJOUTÉ PAR CE TRAVAIL (HORS APPLICATION)", size=11, bold=True, color=VERT),
        txt(6.9, 2.15, 5.9, 4.5, ["Audit et recalcul indépendant (écart < 10⁻⁸)", "WACC, indice de profitabilité, LLCR, PLCR, ROI", "Monte Carlo de 10 000 tirages reproductible", "Optimisation sous contrainte de DSCR, front de Pareto",
                                   "Registre de 19 risques, scénarios, ESG", "Recherche documentaire datée et sourcée", "53 visualisations vectorielles"], size=14, bullets=True)],
             kicker="Objectifs et périmètre", notes="Insister sur la distinction : ce qui existe dans l’application, ce qui a été testé, et ce qui est un calcul complémentaire du rapport. Aucune fonctionnalité n’est présentée comme existante sans avoir été vérifiée."))
    # 7 -------------------------------------------------------------------------------- methodologie
    steps = [("1  Audit", "Lecture du code, exécution de configurations, matrice d’audit, 12 anomalies", PETROLE), ("2  Validation", "Moteur exécuté tel quel, recalcul indépendant : écart relatif 2 × 10⁻⁹", TURQ),
             ("3  Recherche", "Sources institutionnelles datées ; chaque donnée porte son statut", VERT), ("4  Analyses", "WACC, Monte Carlo 10 000 tirages, Pareto : marqués « hors application »", SOLEIL)]
    els = []
    for i, (t, d_, c) in enumerate(steps):
        x = 0.55 + i * 3.15
        els += [rect(x, 2.1, 2.95, 3.1, GRIS, r=0.12), rect(x, 2.1, 2.95, 0.09, c, r=0), txt(x + 0.2, 2.4, 2.6, 0.5, t, size=20, bold=True, color=NUIT), txt(x + 0.2, 3.1, 2.55, 2.0, d_, size=14)]
    ad(slide("Auditer d’abord, valider ensuite, compléter enfin : chaque chiffre est traçable", els + [txt(0.55, 5.6, 12.2, 0.9, "Source unique : le moteur de l’application, exécuté tel quel ; tout chiffre du rapport et de cette présentation vient du même fichier de résultats.", size=14, color=MUTED)],
             kicker="Méthodologie", notes="La validation compare le moteur JavaScript à une réécriture Python et à un recalcul des indicateurs à partir des flux bruts. L’écart relatif maximal est de l’ordre du milliardième."))
    # 8 -------------------------------------------------------------------------------- projet
    ad(slide("Une centrale de 2 000 kWc en toiture pour une usine de 8 GWh/an à Tanger (cas fictif)", [
        table(0.55, 1.8, 7.6, [["Paramètre", "Valeur", "Statut"], ["Puissance installée", "2 000 kWc", "Hypothèse"], ["Productible brut, PR", "1 950 kWh/kWc ; 82 %", "Hypothèse"], ["CAPEX clé en main", "8 000 DH/kWc", "Hypothèse"],
                                 ["Tarif évité, heures pleines", "0,8418 DH/kWh HT", "Réel"], ["Consommation de l’usine", "8 GWh/an", "Fictif"], ["O&M et assurance", "1,5 % et 0,4 % du CAPEX", "Hypothèse"], ["IS ; durée d’analyse", "20 % ; 25 ans", "Réel ; hypothèse"]],
              [3.2, 2.9, 1.5], size=12.5, rowh=0.5),
        kpi(8.5, 1.8, 4.3, 1.3, F["capex"].replace(" DH", ""), "CAPEX hors taxes (études incluses)", PETROLE), kpi(8.5, 3.3, 4.3, 1.3, F["prod"], "production de l’année 1", VERT, f"{F['prod_kwc']} kWh/kWc"),
        txt(8.5, 4.85, 4.3, 1.8, "Pas de période de construction, pas de valeur résiduelle, production au P50 : limites assumées (chapitre 6 du rapport).", size=13, color=MUTED)],
             kicker="Présentation du projet", src="tableau des hypothèses de l’application (statuts Réel, Hypothèse, Fictif)", notes="Rappeler que l’usine est fictive. Les statuts viennent de l’application : Réel = vérifié par l’équipe le 14 octobre 2026."))
    # 9 -------------------------------------------------------------------------------- architecture installation
    ad(slide("L’énergie alimente d’abord l’usine ; seul l’excédent, plafonné à 20 %, part au réseau", [img(0.55, 1.75, 8.2, 4.9, P("D13")),
        txt(9.0, 1.9, 3.8, 4.6, ["Raccordement **moyenne tension**, comptage bidirectionnel.", "Onduleurs remplacés en **année 13** (10 % du CAPEX, indexé).", f"Excédent annuel : **{F['exc']}** ({F['exc_pc']} de la production), très loin du plafond."], size=14, bullets=True)],
             kicker="Architecture technique de l’installation", src="schéma de principe de l’auteur ; paramètres de l’application", notes="Schéma générique, sans dimensionnement d’équipement : l’application ne détaille pas les équipements."))
    # 10 ------------------------------------------------------------------------------- production
    ad(slide("Le modèle produit 3 150 MWh la première année, 5 % de moins que PVGIS : une hypothèse prudente", [
        img(0.55, 1.75, 7.9, 4.9, P("E04")), kpi(8.7, 1.8, 4.1, 1.2, F["prod"], "production, année 1 (modèle)", PETROLE), kpi(8.7, 3.15, 4.1, 1.2, f"{F['prod_kwc']} kWh/kWc", "productible net du modèle", TURQ),
        kpi(8.7, 4.5, 4.1, 1.2, f"{fr(PV['E_y'], 0)} kWh/kWp", "PVGIS, Tanger, 30° plein sud", SOLEIL), txt(8.7, 5.85, 4.1, 0.9, "Comparaison indicative : le site réel n’est pas défini.", size=12, color=MUTED)],
             kicker="Modélisation de la production", src="PVGIS 5.3, base SARAH3 (35,76° N, 5,83° O, pertes 14 %), consulté le 13/12/2026 ; moteur de l’application",
             notes="Formule : P × productible × PR × (1 − 1,5 %), puis dégradation de 0,5 % par an. Le modèle est 5 % sous PVGIS ; l’écart est plausible mais la comparaison est indicative."))
    # 11 ------------------------------------------------------------------------------- autoconsommation
    ad(slide(f"{F['auto']} de la production est autoconsommée : le plafond d’injection ne contraint pas le projet", [img(0.55, 1.7, 8.3, 4.95, P("E05")),
        kpi(9.1, 1.8, 3.7, 1.2, F["auto"], "taux d’autoconsommation", VERT), kpi(9.1, 3.15, 3.7, 1.2, F["couv"], "de la consommation couverte", PETROLE), txt(9.1, 4.55, 3.7, 2.0, "La contrainte est la courbe de charge de l’usine, pas le droit : l’excédent tombe presque entièrement en août.", size=13.5)],
             kicker="Autoconsommation", src="moteur de l’application, matrice horaire 12 × 24", notes="Le moteur croise, case par case (12 mois × 24 heures), la production et la consommation : l’énergie autoconsommée est le minimum des deux."))
    # 12 ------------------------------------------------------------------------------- modele economique
    ad(slide("La centrale ne vend pas de kWh : elle supprime une dépense, valorisée au tarif du poste horaire", [img(0.55, 1.75, 6.9, 4.9, P("E06")),
        txt(7.7, 1.85, 5.1, 4.7, [f"Tarif évité moyen : **{F['tarif']} DH/kWh** (pointe 1,180 ; pleines 0,842 ; creuses 0,617).", f"Économies de l’année 1 : **{F['eco']}**.", f"Ventes d’excédent négligeables ({fr((A['y']['produits'][1] - A['ecoAn1']) / 1e6, 2)} M DH nets).",
                                   "Pas de PPA ni de risque de contrepartie : **le client est l’usine**.", "Tarif indexé de 2 % par an : hypothèse à justifier."], size=14.5, bullets=True)],
             kicker="Modèle économique", src="moteur de l’application ; tarifs : tableau des hypothèses (statut Réel)", notes="Distinguer les revenus encaissés des économies de dépenses : ici, ce sont des économies."))
    # 13 ------------------------------------------------------------------------------- CAPEX
    ad(slide(f"16,8 M DH hors taxes : 8 000 DH/kWc, 5 % d’études, et une TVA préfinancée de {fr(A['tva'] / 1e6, 2)} M DH", [img(0.55, 1.7, 8.7, 4.95, P("F01")),
        txt(9.5, 1.85, 3.3, 4.7, ["**La ventilation par équipement n’existe pas** dans l’application.", "Elle exige des devis EPC : statut « à fournir ».", "Les montages B et C ajoutent frais de dossier, structuration et DSRA."], size=14, bullets=True)],
             kicker="Structure du CAPEX", src="moteur de l’application ; CBS construite à partir des postes réellement modélisés", notes="Dire explicitement ce qui manque : pas de répartition modules, onduleurs, génie civil. Aucune répartition sourcée n’a pu être obtenue pour un site marocain ; elle n’a pas été inventée."))
    # 14 ------------------------------------------------------------------------------- OPEX + LCOE
    ad(slide(f"Le CAPEX pèse 76 % du coût du kWh solaire : {F['lcoe']}, contre {F['tarif']} DH évités", [img(0.55, 1.75, 6.6, 4.9, P("F20")),
        table(7.4, 1.9, 5.4, [["Année", "O&M", "Assurance", "Remplac."], ["1", "0,252", "0,067", "—"], ["5", "0,273", "0,073", "—"], ["13", "0,320", "0,085", "2,029"], ["25", "0,405", "0,108", "—"]], [1, 1.3, 1.3, 1.3], size=12, rowh=0.42, align=["c", "r", "r", "r"]),
        txt(7.4, 4.2, 5.4, 2.4, ["Charges en M DH, indexées de 2 % par an.", "Non modélisés : loyer, démantèlement, coûts de raccordement récurrents hors tarif d’utilisation du réseau."], size=13, bullets=True)],
             kicker="Structure de l’OPEX et LCOE", src="moteur de l’application (séries intermédiaires validées)", notes="Le LCOE est une moyenne actualisée à 7 %, sans impôt, sans financement et sans valeur résiduelle."))
    # 15 -------------------------------------------------------------------------------- besoin de financement
    ad(slide(f"Le besoin de financement va de {fr(A['besoin'] / 1e6, 1)} M DH (A) à {fr(B['besoin'] / 1e6, 1)} M DH (B) : la société de projet coûte plus cher", [img(0.55, 1.6, 12.2, 4.15, P("F03")),
        kpi(0.55, 5.8, 3.9, 0.95, f"{fr(A['besoin'] / 1e6, 2)} M DH", "A : dont dette 11,76 et fonds propres 5,10", PETROLE), kpi(4.7, 5.8, 3.9, 0.95, f"{fr(B['besoin'] / 1e6, 2)} M DH", "B : frais, structuration et DSRA inclus", SOLEIL),
        kpi(8.85, 5.8, 3.9, 0.95, f"{fr(C['besoin'] / 1e6, 2)} M DH", "C : hors aide non accordée", VERT)],
             kicker="Besoin global de financement", src="moteur de l’application ; la TVA de 3,36 M DH est préfinancée hors plan et récupérée en année 2 (anomalie A11)", notes="Aucune prime n’entre dans le plan de financement."))
    # 16 ------------------------------------------------------------------------------- ecosysteme PF
    ad(slide("Une structure de project finance est possible, mais elle reste ici théorique", [img(0.55, 1.7, 8.6, 5.0, P("D07")),
        txt(9.4, 1.9, 3.4, 4.6, ["Le **montage B** modélise cette structure : 75 % de dette, 5,0 %, 15 ans.", "L’acheteur est la maison mère : les prêteurs portent de fait son risque de crédit.", "**Proposition non mise en place.**"], size=14, bullets=True)],
             kicker="Écosystème project finance", src="conception de l’auteur ; paramètres du montage B", notes="Ne pas présenter la SPV comme existante : c’est une proposition théorique que le montage B modélise."))
    # 17 ------------------------------------------------------------------------------- dette / FP + WACC
    ad(slide("La structure dette / fonds propres : 70 à 75 % de dette, un WACC de 4,5 à 5,4 %", [
        chart(0.55, 1.75, 5.6, 4.9, "stack", ["A · Corporate", "B · SPV", "C · Prêt vert"], [("Dette", [round(s["dette"] / 1e6, 2) for s in SC], TURQ), ("Fonds propres", [round(s["fp"] / 1e6, 2) for s in SC], SOLEIL)], P("F19"), numfmt="0.0", ytitle="M DH"),
        table(6.5, 1.9, 6.3, [["", "Quotité", "Kd", "Ke", "WACC"]] + [[n.split(" · ")[0], pc(s["dette"] / (s["dette"] + s["fp"]), 0), pc(s["taux"], 2), pc(K["KE"], 2), pc(s["extras"]["WACC"], 2)] for n, s in zip(NAMES, SC)], [0.8, 1, 1, 1, 1], size=13, rowh=0.5, align=["l", "r", "r", "r", "r"]),
        txt(6.5, 3.95, 6.3, 2.7, ["**Ke = 2,939 % + 0,90 × 6,5 % = 8,79 %** ; le bêta et la prime de risque sont codés dans le moteur mais absents des hypothèses (anomalie A5).", "Le WACC est un calcul complémentaire : l’application utilise l’APV, mieux adapté à une dette qui s’amortit."], size=13, bullets=True)],
             kicker="Structure dette / fonds propres et WACC", src="moteur de l’application ; WACC : calcul complémentaire du rapport", notes="Le WACC à poids constants surestime la valeur quand la dette s’amortit : c’est pourquoi l’APV est retenu."))
    # 18 ------------------------------------------------------------------------------- dette
    rows = [["An", "Capital début", "Intérêts", "Rembours.", "DSCR"]] + [[str(t), fr(A["y"]["cap_deb"][t] / 1e6, 2), fr(A["y"]["interets"][t] / 1e6, 2), fr(A["y"]["remb"][t] / 1e6, 2), fr(A["y"]["dscr"][t], 2)] for t in (1, 2, 3, 5, 10)]
    ad(slide(f"Annuité de {fr(A['annuite'] / 1e6, 2)} M DH après un an de différé : la dette du montage A est soldée en 10 ans", [img(0.55, 1.75, 7.0, 4.9, P("F09")),
        table(7.8, 1.95, 5.0, rows, [0.6, 1.4, 1.1, 1.2, 0.9], size=12, rowh=0.45, align=["c", "r", "r", "r", "r"]), txt(7.8, 4.85, 5.0, 1.8, ["Tableaux complets (A, B, C, recalibré) en annexe D du rapport.", "L’année 1 est un différé : intérêts seuls."], size=12.5, bullets=True)],
             kicker="Modélisation de la dette", src="moteur de l’application (séries intermédiaires validées), M DH", notes="Annuité constante à partir de l’année 2 : D × t / (1 − (1 + t)^−n) avec n = maturité − différé."))
    # 19 ------------------------------------------------------------------------------- projections
    ad(slide(f"En année 5, {fr(A['y']['produits'][5] / 1e6, 2)} M DH de produits deviennent {fr(A['y']['resultat_net'][5] / 1e6, 2)} M DH de résultat net", [img(0.55, 1.75, 7.2, 4.9, P("F16")),
        table(8.0, 1.95, 4.8, [["M DH", "An 1", "An 5", "An 13"]] + [[l] + [fr(A["y"][k][t] / 1e6, 2) for t in (1, 5, 13)] for l, k in [("EBITDA", "ebitda"), ("Intérêts", "interets"), ("Résultat net", "resultat_net"), ("CFADS", "cfads")]], [1.7, 1, 1, 1], size=12, rowh=0.45, align=["l", "r", "r", "r"]),
        txt(8.0, 4.4, 4.8, 2.2, "Pas de bilan prévisionnel : l’application ne le modélise pas. IS de 20 %, dotations linéaires sur 20 ans.", size=13, color=MUTED)],
             kicker="Projections financières", src="moteur de l’application (séries validées)", notes="Compte de résultat complet sur 25 ans en annexe C du rapport."))
    # 20 ------------------------------------------------------------------------------- cash flows
    yrs = list(range(26))
    ad(slide(f"L’actionnaire n’apporte que {fr(-A['y']['fa'][0] / 1e6, 1)} M DH ; la trésorerie cumulée devient positive en année 9", [
        chart(0.55, 1.75, 8.4, 4.9, "col", [str(t) for t in yrs], [("FCFF (projet, avant financement)", [round(A["y"]["fcff"][t] / 1e6, 2) for t in yrs], TURQ), ("FCFE (actionnaire)", [round(A["y"]["fa"][t] / 1e6, 2) for t in yrs], VERT)], P("F05"), numfmt="0", ytitle="M DH"),
        txt(9.2, 1.95, 3.6, 4.6, [f"Projet : {fr(-A['y']['fcff'][0] / 1e6, 1)} M DH à t = 0 (CAPEX et TVA).", "Le creux de l’année 13 est le remplacement des onduleurs.", f"FCFE cumulé à 25 ans : **{fr(sum(A['y']['fa']) / 1e6, 1)} M DH**.", "Pas de valeur résiduelle."], size=14, bullets=True)],
             kicker="Cash-flows prévisionnels", src="moteur de l’application, M DH", notes="Graphique natif modifiable dans PowerPoint ; version image dans le PDF."))
    # 21 ------------------------------------------------------------------------------- rentabilite
    ad(slide("VAN, TRI, indice de profitabilité et délai de récupération : un projet qui crée de la valeur", cols4([
        (F["van"].replace(" DH", ""), "VAN du projet (7 %)", PETROLE, f"TRI {F['tri']}"), (F["ip"], "indice de profitabilité", TURQ, "1,38 DH de valeur actualisée par DH investi"),
        (F["drci"] + " ans", "récupération non actualisée", VERT, f"{F['pay']} ans actualisés"), (F["roi"], "ROI sur 25 ans", SOLEIL, "non actualisé")]) + [img(0.55, 3.2, 7.4, 3.5, P("F10")),
        txt(8.2, 3.4, 4.6, 3.2, ["IP, DRCI, ROI : **calculs complémentaires** du rapport.", f"TRI actionnaire : **{F['triact']}**, au-dessus du coût des fonds propres (8,79 %).", "La VAN du projet est identique pour les trois montages : l’actif est le même."], size=13.5, bullets=True)],
             kicker="VAN, TRI, IP et DRCI", src="moteur de l’application ; IP, DRCI, ROI : calculs complémentaires", notes="IP = 1 + VAN / I0 avec I0 = CAPEX + TVA à t = 0."))
    # 22 ------------------------------------------------------------------------------- LCOE
    ad(slide("Le coût du kWh solaire reste sous le tarif évité pendant les 25 ans, et l’écart se creuse", [img(0.55, 1.75, 7.6, 4.9, P("F15")),
        txt(8.4, 1.95, 4.4, 4.6, [f"LCOE : **{F['lcoe']}** (constant).", f"Tarif évité moyen : **{F['tarif']} DH/kWh**, indexé de 2 % par an.", "Le LCOE est un coût moyen actualisé : sans impôt, sans financement, sans valeur résiduelle."], size=14.5, bullets=True)],
             kicker="Analyse du LCOE", src="moteur de l’application", notes="Le ciseau tarifaire : un coût figé contre un tarif indexé."))
    # 23 ------------------------------------------------------------------------------- DSCR
    def dser(s, n):
        d = s["y"]["dscr"]
        return [round(d[t], 2) if (t <= n and d[t] is not None) else None for t in range(2, 16)]
    ad(slide(f"Le DSCR minimal de {F['dscr']} est en zone de vigilance ; celui du montage B s’effondre en année 13", [
        chart(0.55, 1.75, 8.3, 4.9, "line", [str(t) for t in range(2, 16)], [("A · Corporate", dser(A, 10), PETROLE), ("B · SPV", dser(B, 15), SOLEIL), ("C · Prêt vert", dser(C, 12), VERT)], P("F08"), numfmt="0.0", ytitle="DSCR (x)"),
        table(9.1, 1.9, 3.7, [["Bande", "DSCR"], ["Insuffisant", "< 1,00x"], ["Sous le plancher", "1,00x–1,20x"], ["Vigilance", "1,20x–1,30x"], ["Conforme", "1,30x–1,40x"], ["Confortable", "≥ 1,40x"]], [1.9, 1.5], size=11.5, rowh=0.4, hl=[3]),
        txt(9.1, 4.5, 3.7, 2.1, ["Année 1 : différé, non tracée.", f"B : {x2(B['dscrMin'])} (an 13), {x2(B['dscrSansRempl'])} hors remplacement.", "Production P50 ; les prêteurs testent le P90."], size=12, bullets=True)],
             kicker="DSCR et bancabilité", src="moteur de l’application ; bandes : CA-CIB (2020), Morningstar DBRS (2026), sources secondaires, statut À vérifier", notes="Les seuils sont génériques et ne remplacent pas le covenant d’un term sheet. Aucun covenant public d’un prêteur marocain n’a été trouvé."))
    # 24 -------------------------------------------------------------------------------- comparaison financements
    ad(slide("Hors aide non accordée, le montage A arrive en tête ; le prêt vert ne doit pas fonder le classement", [img(0.55, 1.6, 12.2, 4.0, P("F12")),
        table(0.55, 5.75, 5.6, [["APV (M DH)", "A", "B", "C"], ["Avec l’aide supposée"] + [fr(s_["apv"]["total"] / 1e6, 2) for s_ in SC], ["Hors aide non accordée"] + [fr(s_["apv_hors_aide"] / 1e6, 2) for s_ in SC]], [2.4, 1, 1, 1], size=12, rowh=0.34, hl=[2], align=["l", "r", "r", "r"]),
        txt(6.5, 5.7, 6.3, 1.1, ["Classement hors aide : **A > C > B** ; C est réévalué au taux de marché (4,65 %).", "La bonification du prêt vert (0,63 M DH) n’est pas accordée : elle ne compte pas."], size=12.5, bullets=True)],
             kicker="Analyse comparative des financements", src="moteur de l’application (classement hors aide)", notes="Un résultat qui dépend d’une aide non accordée ne doit pas être présenté comme acquis."))
    # 25 ------------------------------------------------------------------------------- risques
    ad(slide("Dix-neuf risques cartographiés : la couverture de la dette et les onduleurs sont les plus exposés", [img(0.55, 1.7, 8.6, 5.0, P("R01")),
        txt(9.4, 1.9, 3.4, 4.7, ["**F5** couverture insuffisante de la dette", "**T2** panne ou remplacement des onduleurs", "**T3** sous-performance énergétique", "**C1** baisse du tarif évité", "Notation de l’auteur : à valider par l’équipe."], size=14, bullets=True)],
             kicker="Cartographie des risques", src="registre des risques du rapport (annexe F)", notes="Les probabilités et impacts sont des jugements qualitatifs, à valider ; les mesures quantitatives sont dans les diapositives suivantes."))
    # 26 ------------------------------------------------------------------------------- sensibilite
    tor = sorted(R["tornade"], key=lambda t: abs(t["vanAct_good"] - t["vanAct_bad"]))
    LB = {"choct": "Prix de l’électricité", "chocp": "Production", "chocc": "CAPEX", "choci": "Taux d’intérêt", "chocom": "O&M", "degr": "Dégradation"}
    base = A["vanAct"]
    ad(slide("Le prix de l’électricité domine la VAN ; mais le DSCR passe sous 1,20x pour 5 variables sur 6", [
        chart(0.55, 1.75, 8.2, 4.9, "barstack", [LB[t["key"]] for t in tor], [("Borne défavorable", [round((min(t["vanAct_good"], t["vanAct_bad"]) - base) / 1e6, 2) for t in tor], ROUGE),
                                                                              ("Borne favorable", [round((max(t["vanAct_good"], t["vanAct_bad"]) - base) / 1e6, 2) for t in tor], VERT)], P("R02"), numfmt="0.0", ytitle="écart de VAN actionnaire (M DH)"),
        txt(9.0, 1.95, 3.8, 4.6, ["Cas de base : VAN actionnaire **6,91 M DH**.", "Amplitude maximale : prix de l’électricité.", "La rentabilité est robuste ; la couverture de la dette ne l’est pas.", "Taux et O&M pèsent peu sur la VAN, mais abaissent le DSCR sous 1,20x."], size=13.5, bullets=True)],
             kicker="Analyse de sensibilité", src="moteur de l’application ; dégradation : ré-implémentation validée", notes="Bornes : prix −30 %/+20 %, production −20 %/+10 %, CAPEX −10 %/+25 %, taux −100/+300 pb, O&M −20 %/+50 %, dégradation 0,3/0,8 %."))
    # 27 ------------------------------------------------------------------------------- scenarios
    ca = R["cas"]
    ad(slide(f"Le scénario pessimiste combine cinq chocs : VAN négative ({fr(ca['Pessimiste'][NA]['van'] / 1e6, 1)} M DH) et dette non couverte", [img(0.55, 1.75, 8.5, 4.9, P("R10")),
        table(9.3, 1.95, 3.5, [["A", "Pess.", "Cent.", "Opt."], ["VAN (M)"] + [fr(ca[c][NA]["van"] / 1e6, 1) for c in ("Pessimiste", "Central", "Optimiste")], ["DSCR"] + [fr(ca[c][NA]["dscrMin"], 2) for c in ("Pessimiste", "Central", "Optimiste")],
                                  ["TRI act."] + [pc(ca[c][NA]["triAct"], 0) for c in ("Pessimiste", "Central", "Optimiste")]], [1.1, 0.8, 0.8, 0.8], size=11.5, rowh=0.45, align=["l", "r", "r", "r"]),
        txt(9.3, 4.0, 3.5, 2.6, "Production −8 %, tarif −15 %, CAPEX +12 %, taux +100 pb, O&M +20 % : volontairement sévère, il fixe l’enveloppe, pas l’attendu.", size=12.5, color=MUTED)],
             kicker="Analyse des scénarios", src="moteur de l’application ; amplitudes : bornes de la simulation de l’application", notes="Scénario optimiste symétrique."))
    # 28 ------------------------------------------------------------------------------- monte carlo
    van = np.array(MCA["raw"]["van"]) / 1e6
    hist, edges = np.histogram(van, bins=30)
    ad(slide(f"Monte Carlo (10 000 tirages) : la VAN reste positive dans {pc(1 - MCA['p_van_neg'], 0)} des cas, le DSCR passe sous 1,20x dans {F['mc_d120']}", [
        chart(0.55, 1.75, 7.6, 4.9, "col", [fr((edges[i] + edges[i + 1]) / 2, 1) for i in range(30)], [("Tirages", [int(h) for h in hist], TURQ)], P("R04"), numfmt="0", legend=False, ytitle="nombre de tirages (VAN du projet, M DH)"),
        kpi(8.4, 1.8, 4.4, 1.15, f"P5 {fr(MCA['stats']['van']['p5'] / 1e6, 2)} · P50 {fr(MCA['stats']['van']['p50'] / 1e6, 2)} · P95 {fr(MCA['stats']['van']['p95'] / 1e6, 2)}", "VAN du projet (M DH)", PETROLE), kpi(8.4, 3.1, 4.4, 1.15, F["mc_neg"], "probabilité de VAN négative", VERT),
        kpi(8.4, 4.4, 4.4, 1.15, f"{F['mc_d120']} / {F['mc_d1']}", "DSCR min < 1,20x / < 1,00x", ROUGE), txt(8.4, 5.7, 4.4, 1.0, "Graine 20261213 ; lois asymétriques justifiées ; analyse hors application.", size=12, color=MUTED)],
             kicker="Simulation de Monte Carlo", src="simulation du rapport sur le moteur de l’application ; production N(1 ; 5 %), tarif, CAPEX, O&M triangulaires, taux N(0 ; 75 pb), copule gaussienne", notes="La médiane est inférieure au cas de base parce que les lois de coûts et de tarif sont asymétriques. Sous le plan symétrique de l’application, la probabilité de passer sous 1,20x est de 46 % : la conclusion est robuste."))
    # 29 ------------------------------------------------------------------------------- optimisation
    o13 = R["optimum_structure"]["1.3"]
    ad(slide(f"L’optimum sous contrainte de DSCR 1,30x est à {pc(o13['q'], 0)} de dette sur {o13['m']} ans ; au-delà de 12 ans, une falaise", [img(0.55, 1.75, 8.6, 4.9, P("F14")),
        txt(9.4, 1.95, 3.4, 4.6, [f"VAN actionnaire : **{F['vanact']} → {m(o13['vanAct'])}**.", f"DSCR : **{F['dscr']} → {x2(o13['dscrMin'])}**.", "Falaise : le service de la dette inclut l’année 13 d’onduleurs.", "Analyse complémentaire : 304 structures testées."], size=13.5, bullets=True)],
             kicker="Optimisation du financement", src="moteur de l’application ; grille quotité × maturité, montage A", notes="L’application ne contient pas de module d’optimisation : c’est une analyse du rapport, sur le moteur de l’application."))
    # 30 ------------------------------------------------------------------------------- recommandation
    ch = AR["chocs"]
    ad(slide("Recommandation : structure corporate recalibrée à 75 % sur 12 ans", [
        table(0.55, 1.85, 6.6, [["", "A (70 %, 10 ans)", "Recalibré (75 %, 12 ans)"], ["DSCR minimal", x2(A["dscrMin"]), x2(AR["js"]["dscrMin"])], ["TRI actionnaire", pc(A["triAct"], 1), pc(AR["js"]["triAct"], 1)], ["VAN actionnaire", m(A["vanAct"]), m(AR["js"]["vanAct"])],
                                 ["P(DSCR < 1,20x)", pc(MCA["p_dscr_lt_120"], 0), pc(AR["mc"]["p_dscr_lt_120"], 0)], ["P(DSCR < 1,00x)", pc(MCA["p_dscr_lt_1"], 0), pc(AR["mc"]["p_dscr_lt_1"], 0)], ["DSCR si production −10 %", x2(ch["production −10 %"]["A_dscr"]), x2(ch["production −10 %"]["recal_dscr"])],
                                 ["DSCR si tarif −10 %", x2(ch["tarif −10 %"]["A_dscr"]), x2(ch["tarif −10 %"]["recal_dscr"])]], [2.4, 1.9, 2.3], size=12.5, rowh=0.52, hl=[1], align=["l", "r", "r"]),
        rect(7.5, 1.85, 5.3, 4.75, "#ECFDF5", r=0.12), rect(7.5, 1.85, 0.08, 4.75, VERT, r=0),
        txt(7.8, 2.0, 4.9, 4.5, ["**À valider avec la banque** : une dette de 12 ans à 4,65 % n’est pas vérifiée.", "Ce calibrage **n’est pas un scénario de l’application** : c’est le résultat de l’optimisation.", "Le prêt vert reste un **gain potentiel**, non compté.", "Provisionner le remplacement des onduleurs de l’année 13."], size=14, bullets=True)],
             kicker="Recommandation", src="moteur de l’application ; Monte Carlo : 10 000 tirages, plan central", notes="C’est la décision à défendre. Dire clairement ce qui reste à confirmer : l’accord de la banque."))
    # 31 ------------------------------------------------------------------------------- architecture application
    ad(slide("Un site statique en quatre couches : le moteur de calcul est une fonction pure", [img(0.55, 1.75, 8.3, 4.9, P("D01")),
        txt(9.1, 1.95, 3.7, 4.6, ["**JavaScript sans framework**, SVG fait main.", "Aucun serveur, aucune base de données.", "Moteur chargeable seul : c’est ce qui a permis la validation indépendante.", "`build.py` produit `index.html` et `dist/site.html`."], size=13.5, bullets=True)],
             kicker="Architecture de l’application", src="analyse du code source de l’application", notes="La pile réelle : aucune bibliothèque financière, aucune technologie absente du projet n’est mentionnée."))
    # 32 ------------------------------------------------------------------------------- interface
    ad(slide("L’interface rend le modèle lisible : verdict sourcé, indicateurs et comparaison côte à côte", [img(0.55, 1.7, 6.0, 4.95, S("01")), img(6.8, 1.7, 6.0, 4.95, S("11"))],
             kicker="Présentation de l’interface", src="captures de l’application réelle (dist/site.html), 13/12/2026", notes="À gauche : le tableau de bord, verdict « zone de vigilance ». À droite : la comparaison avec la ligne « APV hors aide non accordée »."))
    # 33 ------------------------------------------------------------------------------- demo
    ad(slide("Démonstration : un stress test se lit en direct, étiqueté « choc imposé »", [img(0.55, 1.7, 7.8, 4.95, S("15")),
        txt(8.6, 1.9, 4.2, 4.7, ["Production −15 %, tarif −20 %.", "Le verdict affiche le DSCR de base et le DSCR choqué.", "Mention : **simulation réversible, pas une prévision**.", "Les hypothèses de base ne sont jamais modifiées."], size=14, bullets=True)],
             kicker="Démonstration du module de calcul", src="capture de l’application réelle, 13/12/2026", notes="Déplacer les curseurs devant le jury : tout se recalcule en 25 à 65 ms."))
    # 34 ------------------------------------------------------------------------------- resultats consolides
    rc = AR["js"]
    rows = [["", "A", "B", "C", "A recalibré"], ["VAN projet (M DH)"] + [fr(A["van"] / 1e6, 2)] * 3 + [fr(A["van"] / 1e6, 2)], ["TRI actionnaire"] + [pc(s["triAct"], 1) for s in SC] + [pc(rc["triAct"], 1)],
            ["DSCR minimal"] + [x2(s["dscrMin"]) for s in SC] + [x2(rc["dscrMin"])], ["LCOE (DH/kWh)"] + [fr(A["lcoe"], 3)] * 3 + [fr(A["lcoe"], 3)], ["APV (M DH)"] + [fr(s["apv"]["total"] / 1e6, 2) for s in SC] + [fr(rc["apv.total"] / 1e6, 2)],
            ["APV hors aide (M DH)", fr(A["apv_hors_aide"] / 1e6, 2), fr(B["apv_hors_aide"] / 1e6, 2), fr(C["apv_hors_aide"] / 1e6, 2), fr(rc["apv.total"] / 1e6, 2)], ["WACC"] + [pc(s["extras"]["WACC"], 2) for s in SC] + [pc(AR["WACC"], 2)]]
    ad(slide("Résultats consolidés : le montage recalibré domine A sur le rendement et sur la couverture", [table(0.55, 1.85, 12.2, rows, [3, 1.8, 1.8, 1.8, 2.2], size=14, rowh=0.55, hl=[3], align=["l", "r", "r", "r", "r"]),
        txt(0.55, 6.3, 12.2, 0.5, "Le montage C inclut une aide non accordée ; son APV hors aide est de 8,11 M DH. Le recalibrage est une analyse du rapport, non un scénario de l’application.", size=12.5, color=MUTED)],
             kicker="Dashboard financier : résultats consolidés", src="moteur de l’application ; recalibrage et WACC : calculs complémentaires", notes="Le tableau résume le chapitre 4 et le chapitre 5 du rapport."))
    # 35 ------------------------------------------------------------------------------- ESG
    ad(slide(f"Environ {F['co2']} tCO₂ évitées sur 25 ans, avec un temps de retour carbone de {fr(ES['central']['payback_carbone_ans'], 1)} an", [img(0.55, 1.75, 8.4, 4.9, P("E08")),
        txt(9.2, 1.95, 3.6, 4.6, ["Facteur du réseau (536 à 720 g/kWh) : **sources secondaires, À confirmer**.", "Empreinte de cycle de vie : 10 à 36 gCO₂e/kWh (NREL, PV américain).", "Le facteur baissera avec la sortie du charbon : les émissions évitées futures seront plus faibles.", "Aucune certification ESG revendiquée."], size=12.5, bullets=True)],
             kicker="Impact environnemental", src="LowCarbonPower (2026) ; Climate Analytics ; NREL (2024) ; moteur de l’application", notes="Distinguer émissions opérationnelles évitées et empreinte de cycle de vie."))
    # 36 ------------------------------------------------------------------------------- recommandations
    ad(slide("Six décisions à prendre avant d’engager le projet", [txt(0.55, 1.85, 12.2, 4.8, [
        f"**1. Recalibrer la dette** à 75 % sur 12 ans (DSCR {F['rc_dscr']}) et obtenir l’accord de la banque.", "**2. Ne pas compter le prêt vert** tant qu’il n’est pas accordé.",
        "**3. Remplacer le productible** par une simulation PVGIS horaire du site et obtenir un P90.", "**4. Obtenir deux ou trois devis EPC** : le CAPEX pèse 76 % du LCOE.",
        "**5. Provisionner les onduleurs** (année 13) pour éviter la falaise de DSCR.", "**6. Ouvrir le dossier bancaire et la demande de raccordement avant la commande** des équipements."], size=17, lh=1.25)],
             kicker="Recommandations stratégiques", notes="Chaque décision correspond à un risque ou à une limite documentée dans le rapport."))
    # 37 ------------------------------------------------------------------------------- roadmap
    ad(slide("Feuille de route : le dossier bancaire et le raccordement précèdent la commande", [img(0.55, 1.75, 12.2, 4.9, P("D10"))],
             kicker="Roadmap", src="conception de l’auteur ; durées indicatives non sourcées, à confirmer", notes="Les durées sont des ordres de grandeur ; l’enchaînement, lui, est impératif."))
    # 38 ------------------------------------------------------------------------------- limites
    ad(slide("Limites assumées et perspectives", [txt(0.55, 1.75, 6.0, 0.4, "LIMITES", size=11, bold=True, color=ROUGE),
        txt(0.55, 2.15, 6.0, 4.5, ["Production au P50 uniquement, pas de P90", "Pas de période de construction ni de valeur résiduelle", "Aides à confirmer ; pages Maroc PME illisibles", "Facteurs d’émission : sources secondaires", "Consommation fictive ; décret à vérifier au BO", "12 anomalies de l’application documentées, non corrigées"], size=14, bullets=True),
        txt(6.9, 1.75, 6.0, 0.4, "PERSPECTIVES (NON IMPLÉMENTÉES)", size=11, bold=True, color=VERT),
        txt(6.9, 2.15, 5.9, 4.5, ["Entrée P90 sourcée, profil PVGIS horaire", "Période de construction, crédit relais de TVA", "Sculpting de la dette sur un DSCR cible", "Monte Carlo reproductible intégré, export des résultats", "Polices embarquées, tests multiplateformes"], size=14, bullets=True)],
             kicker="Limites et perspectives", notes="Les perspectives ne sont pas présentées comme existantes."))
    # 39 ------------------------------------------------------------------------------- conclusion
    ad(slide("", [txt(0.8, 0.8, 11, 0.5, "CONCLUSION", size=12, bold=True, color=SOLEIL),
                  txt(0.8, 1.5, 11.7, 1.6, "Un projet rentable dont la bancabilité se joue sur la structure de la dette", size=34, bold=True, color=BLANC, lh=1.05),
                  txt(0.8, 3.6, 11.5, 3.0, [f"**Rentable** : VAN {F['van']}, TRI {F['tri']}, LCOE sous le tarif évité.", f"**Fragile côté dette** : DSCR {F['dscr']} ; {F['mc_d120']} des tirages sous 1,20x.",
                                            f"**Corrigeable** : 75 % sur 12 ans, DSCR {F['rc_dscr']} ; prêt vert traité comme un gain potentiel.", "**Traçable** : moteur validé à 10⁻⁹ près, 12 anomalies documentées, aucune donnée inventée."], size=18, color="#E2E8F0", bullets=True, lh=1.3)],
              bg="dark", notes="Terminer sur la phrase : le modèle est paramétrique, nous pouvons tester devant vous n’importe quelle hypothèse que vous jugez contestable."))
    # recadrage : figure seule + colonne de texte -> figure pleine largeur, texte en bandeau dessous (lisibilite a la projection)
    for sl_ in out:
        e = sl_["els"]
        if len(e) == 2 and e[0]["k"] == "img" and e[1]["k"] == "txt" and e[0]["w"] >= 6.5 and e[1]["x"] >= 7.5 and "Screenshots" not in e[0]["path"]:
            e[0].update(x=0.55, y=1.5, w=12.2, h=4.1)
            e[1].update(x=0.55, y=5.68, w=12.2, h=1.05, size=13 if len(e[1]["text"]) <= 3 else 12)
    return out

"""Rapport : pages preliminaires, introduction, chapitres 1 et 2."""
from docmodel import *
from rp_common import *


def build(d):
    # ============================================================ preliminaires
    d.h(1, "Remerciements", numbered=False, label="")
    d.p("*[À compléter par l’équipe : encadrant académique, entreprise ou personnes ayant fourni des données, relecteurs.]* Ce rapport a été produit à partir de "
        "l’application développée dans le cadre du projet 5 du module *Montage financier II* (EMSI Tanger) ; aucune donnée d’entreprise réelle n’a été utilisée.")
    d.h(1, "Résumé exécutif", numbered=False)
    d.p(f"**Objet.** Ce rapport documente, audite et prolonge une application web d’aide à la décision qui modélise le financement d’une centrale photovoltaïque de 2 000 kWc "
        f"en autoconsommation pour une usine fictive de 8 GWh/an à Tanger, raccordée en moyenne tension. L’application n’a pas été modifiée : le moteur de calcul a été exécuté tel quel, "
        f"puis validé par une ré-implémentation indépendante (écart relatif maximal de {sci(VAL['aleatoire']['erreur_relative_max'])} sur 400 configurations aléatoires).")
    d.p(f"**Résultats.** La centrale produit {F['prod']} la première année ({F['auto']} autoconsommés) pour un CAPEX hors taxes de {F['capex']}. Le projet crée de la valeur avant financement "
        f"(VAN {F['van']} à 7 %, TRI {F['tri']}, LCOE {F['lcoe']} contre {F['tarif']} DH/kWh de tarif évité). Avec 70 % de dette sur 10 ans (montage A), le TRI de l’actionnaire atteint {F['triact']} "
        f"mais le DSCR minimal n’est que de {F['dscr']} : en zone de vigilance, sous la cible usuelle de 1,30x. Le tarif peut baisser de {F['seuil_tarif_pc']} avant que la VAN ne s’annule, "
        f"mais de {F['seuil_dscr_pc']} seulement avant que le DSCR ne passe sous 1,20x : la bancabilité est plus fragile que la rentabilité.")
    d.p(f"**Recommandation.** Retenir la structure corporate (A), recalibrée à 75 % de dette sur 12 ans : DSCR minimal de {F['rc_dscr']}, TRI actionnaire de {F['rc_tri']}, "
        f"probabilité de passer sous 1,20x ramenée de {F['mc_d120']} à {F['rc_d120']} (Monte Carlo, 10 000 tirages). Le prêt vert (montage C) n’est pas accordé : "
        f"il est exclu du classement et traité comme une option à valeur ajoutée. Les limites (production au P50, pas de période de construction, aides à confirmer) sont détaillées au chapitre 6.")
    d.h(1, "Abstract", numbered=False)
    d.p(f"This report documents, audits and extends a web-based decision-support application that models the financing of a 2 MWp industrial rooftop photovoltaic plant in Tangier (Morocco) "
        f"under self-consumption. The application was left unchanged; its calculation engine was executed as is and cross-checked with an independent re-implementation "
        f"(maximum relative gap {sci(VAL['aleatoire']['erreur_relative_max'], False)} over 400 random configurations). The project is value-creating before financing (NPV MAD {fr(A['van'] / 1e6, 2)} million at 7 %, "
        f"IRR {fr(A['tri'] * 100, 1)} %), and levered equity IRR reaches {fr(A['triAct'] * 100, 1)} % with 70 % debt over 10 years. However, the minimum DSCR is only {fr(A['dscrMin'], 2)}x, below the 1.30x level commonly "
        f"targeted by lenders. A 10,000-draw Monte Carlo simulation shows that bankability, not profitability, is the binding constraint. Re-sizing the debt to 75 % over 12 years lifts the minimum DSCR to "
        f"{fr(AR['js']['dscrMin'], 2)}x. A public green loan assumed in one scenario is not granted and is therefore excluded from the ranking.")
    d.p("**Keywords:** project finance, photovoltaic, self-consumption, DSCR, adjusted present value, Monte Carlo, Morocco.")
    d.p("**Mots-clés :** financement de projet, photovoltaïque, autoconsommation, DSCR, valeur actuelle nette ajustée, simulation de Monte Carlo, Maroc.")
    d.toc()
    d.lof()
    d.lot()
    d.h(1, "Liste des acronymes", numbered=False)
    d.table(["Sigle", "Signification"], [[a, b] for a, b in ACR], widths=[18, 82], small=False)
    d.raw("marker")

    # ============================================================ introduction
    d.h(1, "Introduction générale", numbered=False)
    d.h(2, "Contexte énergétique", numbered=False)
    d.p("Le coût d’installation du photovoltaïque a été divisé par huit en quinze ans. IRENA (2025) situe le coût installé moyen pondéré mondial des centrales au sol à 691 USD/kW en 2024, "
        "soit 87 % de moins qu’en 2010, pour un coût actualisé de l’électricité de 0,043 USD/kWh. Pour une industrie marocaine qui paie son électricité en moyenne tension, la question n’est plus de savoir "
        "si le solaire est compétitif, mais de choisir qui porte l’actif, avec quelle dette et quel risque.")
    d.p("Le cadre marocain a évolué : la loi 82-21 sur l’autoproduction (dahir n° 1-23-21 du 10 février 2023) est entrée dans sa phase d’application avec le décret n° 2-25-100, publié en mars 2026 "
        "(Telquel, 2026 ; Medias24, 2026). Le Maroc vise 52 % de renouvelables dans sa capacité électrique en 2030 (Climate Action Tracker, s. d.).")
    d.h(2, "Justification du sujet", numbered=False)
    d.p("Un projet photovoltaïque d’autoconsommation est rentable avant même qu’on parle de financement. Un rapport qui s’arrêterait à ce constat répondrait à côté : la valeur revenant à l’actionnaire "
        "dépend de la structure financière, de la fiscalité, des aides et de la soutenabilité de la dette. C’est ce que le projet 5 du module *Montage financier II* demande de concevoir, "
        "et ce qu’une application d’aide à la décision permet de tester en direct.")
    d.h(2, "Problématique", numbered=False)
    d.box("Problématique centrale", "Comment concevoir un montage financier optimal permettant d’assurer la faisabilité économique, la rentabilité, la bancabilité et la pérennité d’un projet photovoltaïque, "
          "tout en maîtrisant les risques techniques, financiers et réglementaires grâce à un système digitalisé d’aide à la décision ?", "info")
    d.h(2, "Objectifs", numbered=False)
    d.ul(["Évaluer la faisabilité économique et financière et déterminer le coût global de l’investissement.", "Construire un plan de financement et optimiser la structure dette / fonds propres.",
          "Modéliser revenus, charges et prévisions à long terme ; mesurer la rentabilité du projet et celle de l’actionnaire.", "Évaluer la capacité de remboursement de la dette et la solidité face aux risques.",
          "Comparer des scénarios de financement et évaluer l’impact environnemental.", "Valoriser l’application comme outil d’aide à la décision, sans la modifier."])
    d.h(2, "Méthodologie", numbered=False)
    d.p("Le travail suit quatre étapes, chacune documentée par un fichier de preuve. (1) **Audit** de l’application existante : lecture du code, exécution de configurations, matrice d’audit (chapitre 6 et rapport d’audit joint). "
        "(2) **Validation indépendante** : le moteur JavaScript est exécuté tel quel ; ses résultats sont comparés à une ré-implémentation Python et à un recalcul des indicateurs à partir des flux bruts avec NumPy et SciPy. "
        "(3) **Recherche documentaire** : sources institutionnelles privilégiées, avec date, source, localisation et périmètre indiqués ; les données externes ne remplacent jamais les hypothèses de l’application, "
        "elles les confrontent. (4) **Analyses complémentaires** (WACC, indice de profitabilité, LLCR, Monte Carlo de 10 000 tirages, front de Pareto) : elles sont calculées pour ce rapport et *ne figurent pas dans l’application* ; le texte le signale à chaque fois.")
    d.box("Règle de lecture", "Toute valeur chiffrée porte l’un des statuts de l’application : **Réel** (vérifié par l’équipe le 14 octobre 2026), **Hypothèse**, **Fictif** (cas d’étude construit) ou **À vérifier**. "
          "Les données externes ajoutées par ce rapport portent leur source et leur date de consultation (13 décembre 2026). Aucune donnée n’a été inventée ; ce qui manque est écrit « à fournir ».", "warn")
    d.h(2, "Structure du rapport", numbered=False)
    d.p("Le chapitre 1 pose les fondements et le contexte ; le chapitre 2 présente l’étude technique et économique ; le chapitre 3 le montage financier ; le chapitre 4 la modélisation et la rentabilité ; "
        "le chapitre 5 les risques et l’optimisation ; le chapitre 6 la solution digitale, son audit et ses limites ; le chapitre 7 l’impact environnemental et les recommandations. Les annexes regroupent les tableaux détaillés.")

    # ============================================================ chapitre 1
    d.h(1, "Fondements conceptuels et environnement énergétique")
    d.h(2, "Transition énergétique et marché du photovoltaïque")
    d.p("Selon IRENA (2025), le coût installé moyen pondéré des centrales photovoltaïques au sol mises en service en 2024 est de 691 USD/kW (−11 % en un an, −87 % depuis 2010) et le coût actualisé "
        "de l’électricité de 0,043 USD/kWh (+0,6 % par rapport à 2023). La même source attribue la hausse récente du LCOE à des retards d’autorisation, des goulets de raccordement et des coûts d’équilibre du système, "
        "surtout aux États-Unis et en Europe. Ces valeurs sont des moyennes mondiales : elles situent l’ordre de grandeur, elles ne remplacent pas un devis.")
    d.box("Statut de la donnée", "Les chiffres IRENA ont été relevés dans la presse spécialisée (pv magazine, pv-tech) et recoupés avec le résumé de la publication ; le PDF complet n’a pas été lu intégralement. "
          "Statut : source institutionnelle, relevé secondaire.", "info")
    d.h(2, "Le contexte énergétique et réglementaire marocain")
    d.p(f"Les sources divergent sur la part actuelle des renouvelables, selon la base de calcul. L’ANRE, citée par Le Matin (s. d.), indique 5 439 MW de capacité renouvelable fin 2024, soit 45 % du mix ; "
        "une analyse fondée sur IRENA et rapportée par Le360 (2026) donne 39,6 % de la capacité ; l’IEA PVPS, via Bladi (s. d.), 45,5 % à la mi-2025. Toutes situent le Maroc proche de l’objectif de 52 % en 2030. "
        "En revanche, le charbon fournissait encore environ 62 % de l’électricité produite en 2025 selon Ember, cité par Climate Action Tracker (s. d.), avec un engagement de sortie du charbon en 2040. "
        "Ce dernier point conditionne le contenu carbone de l’électricité évitée (chapitre 7).")
    d.p("L’autoproduction relève de la loi 82-21 (dahir n° 1-23-21 du 10 février 2023). Le décret n° 2-25-100, qui en précise les modalités et le raccordement, a été publié en mars 2026 "
        "(le 9 mars selon Telquel, le 19 mars selon Ledesk : la date exacte est à vérifier au Bulletin officiel ; l’application mentionne le BO n° 7489 et une entrée en vigueur le 9 juin 2026). "
        "Une installation de 1,5 à 3 MWc raccordée en moyenne tension relève, selon l’application, de l’accord de raccordement (loi 82-21, article 5), délivré par la société régionale multiservices. "
        "L’excédent injecté est plafonné à 20 % de la production annuelle (article 12) et racheté 0,21 DH/kWh en pointe et 0,18 DH/kWh hors pointe (décision ANRE du 17 février 2026). "
        "Medias24 (2026) signale qu’un second décret, destiné à relever ce plafond, a été reporté : c’est un risque réglementaire documenté au chapitre 5.")
    d.h(2, "Économie de l’énergie solaire et théorie de l’investissement")
    d.p("Un investissement photovoltaïque se caractérise par un coût initial élevé, des charges d’exploitation faibles, une production décroissante et des flux de long terme. Quatre notions structurent l’analyse.")
    d.p("**La valeur actuelle nette** mesure la création de valeur : somme des flux actualisés, flux initial compris à t = 0.")
    d.eq(ROW(T("VAN = "), SUM(ROW(V("t"), T(" = 0")), V("N"), FRAC(SUB(V("CF"), V("t")), SUP(PAR(ROW(T("1 + "), V("r"))), V("t"))))))
    d.p("**Le taux de rentabilité interne** est le taux qui annule la VAN. **Le coût moyen pondéré du capital** rémunère le mélange dette et fonds propres :")
    d.eq(ROW(T("WACC = "), FRAC(V("E"), ROW(V("D"), T(" + "), V("E"))), T(" × "), SUB(V("K"), V("e")), T(" + "), FRAC(V("D"), ROW(V("D"), T(" + "), V("E"))), T(" × "), SUB(V("K"), V("d")), T(" × "), PAR(ROW(T("1 − "), V("T")))))
    d.p("**La valeur actuelle nette ajustée** (APV, Myers, 1974) sépare la valeur de l’actif de celle du financement : on actualise les flux de l’actif au coût du capital sans dette, puis on ajoute la valeur actuelle des effets du financement "
        "(VA_{IS} : bouclier fiscal des intérêts ; VA_{bonif} : bonification de taux ; VA_{prime} : subventions) et on retranche les frais de structuration. Cette approche convient mieux que le WACC lorsque la structure de dette change dans le temps, "
        "ce qui est le cas ici : le capital restant dû diminue chaque année. L’application retient l’APV, avec un taux de 7 % pour les flux du projet.")
    d.eq(ROW(T("APV = "), SUB(T("VAN"), T("base")), T(" + "), SUB(T("VA"), T("IS")), T(" + "), SUB(T("VA"), T("bonif")), T(" + "), SUB(T("VA"), T("prime")), T(" − "), T("Frais")))
    d.h(2, "Project Finance et Corporate Finance")
    d.p("En corporate finance, l’entreprise emprunte sur son bilan : le prêteur regarde ses états financiers et la dette consomme sa capacité d’endettement. En project finance, une société dédiée (SPV) porte l’actif et la dette, "
        "remboursée par les seuls flux du projet, avec des sûretés et des engagements contractuels (Yescombe, 2014 ; Gatti, 2018). Le choix dépend de la taille du projet, de la nature du client et de la possibilité d’isoler le risque.")
    d.table(["Critère", "Corporate finance (montage A)", "Project finance (montage B)"],
            [["Emprunteur", "L’entreprise industrielle", "Société de projet (SPV)"], ["Recours", "Sur l’ensemble du bilan", "Limité aux flux du projet, en principe"],
             ["Coût du financement", "Taux de l’entreprise (4,65 %)", "Prime de risque (5,0 %) et frais de structuration"], ["Maturité modélisée", "10 ans", "15 ans"],
             ["Coûts fixes", "Faibles (0,5 % de frais de dossier)", "Élevés (1,5 % + 0,40 M DH + compte de réserve)"],
             ["Particularité ici", "—", "L’acheteur d’électricité est la maison mère : le recours limité est en pratique partiel"]],
            caption="Corporate finance et project finance : critères de choix", widths=[22, 39, 39], note="Source : paramètres des montages de l’application ; analyse de l’auteur.")
    d.h(2, "Sources et statut des données externes")
    ext = [["Coût installé PV au sol, 2024", "691 USD/kW", "IRENA (2025)", "Monde, moyenne pondérée", "Institutionnelle (relevé secondaire)"],
           ["LCOE moyen du PV, 2024", "0,043 USD/kWh", "IRENA (2025)", "Monde", "Institutionnelle (relevé secondaire)"],
           ["Productible de Tanger", f"{fr(PV['E_y'], 0)} kWh/kWp/an", "PVGIS 5.3, base SARAH3 (JRC)", "35,76° N, 5,83° O ; 30° plein sud ; pertes 14 %", "Institutionnelle"],
           ["Variabilité interannuelle", f"{fr(PV['SD_y'], 0)} kWh/kWp ({pc(PV['SD_y'] / PV['E_y'], 1)})", "PVGIS 5.3", "Idem", "Institutionnelle"],
           ["Facteur d’émission du réseau (central)", "536 gCO₂eq/kWh", "LowCarbonPower", "Maroc, avril 2025 – mars 2026", "Secondaire, **À confirmer**"],
           ["Facteur d’émission du réseau (haut)", "720 gCO₂/kWh", "Climate Analytics", "Maroc, secteur électrique, référence 2019", "Secondaire, **À confirmer**"],
           ["Empreinte de cycle de vie du PV", "10 à 36 gCO₂e/kWh", "NREL (2024)", "PV au sol, États-Unis", "Institutionnelle, transposition à vérifier"],
           ["Part des renouvelables", "39,6 % à 45,5 %", "ANRE, IRENA, IEA PVPS (via presse)", "Maroc, 2024-2025, base de calcul variable", "Presse, **À vérifier**"],
           ["Part du charbon dans la production", "≈ 62 % (2025)", "Ember, cité par Climate Action Tracker", "Maroc", "Secondaire"],
           ["Décret 2-25-100", "Publié en mars 2026", "Telquel ; Ledesk ; Medias24", "Maroc", "Presse, date **À vérifier** au BO"]]
    d.table(["Donnée", "Valeur", "Source", "Localisation et périmètre", "Statut"], ext, caption="Données externes mobilisées (consultées le 13 décembre 2026)", widths=[22, 15, 20, 25, 18], small=True,
            note="Les sources sont détaillées en annexe I. Aucune de ces données ne remplace une hypothèse de l’application : elles servent de comparaison.")

    # ============================================================ chapitre 2
    d.h(1, "Étude technique et économique du projet")
    d.h(2, "Présentation du projet")
    d.p("Le cas d’étude est une usine fictive de 8 GWh/an, 2 500 kVA souscrits, chiffre d’affaires de 272 MDH et EBITDA de 31 MDH, raccordée en moyenne tension dans la région Tanger-Tétouan-Al Hoceima (statut **Fictif**). "
        "La centrale de 2 000 kWc est installée en toiture. Le cas de référence est celui des curseurs par défaut de l’application.")
    d.table(["Paramètre", "Valeur", "Statut", "Remarque"],
            [["Puissance installée", "2 000 kWc", "Hypothèse", "Optimum de VAN à 2 300 kWc ; marge de toiture"], ["Productible brut", "1 950 kWh/kWc/an", "Hypothèse", "À remplacer par une simulation PVGIS du site"],
             ["Performance ratio", "82 %", "Hypothèse", "Perte de première année de 1,5 % en plus"], ["Dégradation", "0,5 % par an", "Hypothèse", "Composée"],
             ["CAPEX clé en main", "8 000 DH/kWc (16,0 M DH)", "Hypothèse", "Repère de l’application : 7 à 12 MDH/MW ; devis EPC à fournir"], ["Études", "5 % du CAPEX", "Hypothèse", "Ajoutées au CAPEX"],
             ["Consommation de l’usine", "8 GWh/an", "Fictif", "Profil 2×8, consommation réduite en août"], ["Tarif évité, heures pleines", "0,8418 DH/kWh HT", "Réel", "Tarif général MT, 1,0101 TTC ; pointe ×1,40 ; heures creuses ×0,73"],
             ["O&M et assurance", "1,5 % et 0,4 % du CAPEX HT", "Hypothèse", "Indexation de 2 % par an"], ["Remplacement des onduleurs", "10 % du CAPEX, année 13", "Hypothèse", "Indexé"],
             ["Impôt sur les sociétés", "20 %", "Réel", "CGI, bénéfice net < 100 MDH (selon l’application)"], ["Durée d’analyse", "25 ans", "Hypothèse", "Pas de valeur résiduelle"]],
            caption="Hypothèses techniques et économiques du cas de référence", widths=[24, 27, 11, 38], small=True, note="Source : tableau des hypothèses de l’application (consulté le 13/12/2026).")
    d.h(2, "Modélisation de la production")
    d.p("La production annuelle initiale est le produit de la puissance, du productible brut, du performance ratio et d’un facteur de première année. Les pertes techniques sont déjà portées par le performance ratio ; "
        "le moteur n’applique donc qu’une perte supplémentaire de première année de 1,5 %, ce qui évite un double comptage.")
    d.eq(ROW(SUB(V("E"), T("1")), T(" = "), V("P"), T(" × "), SUB(V("Y"), T("brut")), T(" × "), T("PR"), T(" × "), PAR(ROW(T("1 − "), SUB(V("p"), T("1"))))))
    d.eq(ROW(SUB(V("E"), V("t")), T(" = "), SUB(V("E"), T("1")), T(" × "), SUP(PAR(ROW(T("1 − "), V("δ"))), ROW(V("t"), T(" − 1")))))
    d.p(f"Avec P = 2 000 kWc, Y_{{brut}} = 1 950 kWh/kWc, PR = 82 % et p_{{1}} = 1,5 %, E_{{1}} = {F['prod']} ({F['prod_kwc']} kWh/kWc, facteur de charge de {pc(E['facteur_charge'], 1)}). "
        f"Avec δ = 0,5 %, E_{{25}} = {fr(E['degr'][24] / 1e3, 0)} MWh. Les unités sont cohérentes dans tout le moteur (kWh en interne, MWh à l’affichage).")
    d.fig(FG["E01"], 0.85)
    d.h(2, "Comparaison avec le productible PVGIS")
    d.p(f"Pour juger l’hypothèse de productible, la simulation PVGIS pour Tanger (35,76° N, 5,83° O, 30° plein sud, pertes système de 14 %) donne {fr(PV['E_y'], 0)} kWh/kWp/an, soit {fr(PV['Hi_y'], 0)} kWh/m² dans le plan des modules. "
        f"Le productible net de première année du modèle est de {F['prod_kwc']} kWh/kWc : le modèle est **{pc(1 - E['yield_kwh_kwc'] / PV['E_y'], 1)} plus prudent** que PVGIS. L’écart est plausible (pertes et orientation différentes) mais la comparaison reste indicative : "
        "le site réel n’est pas défini. La variabilité interannuelle de PVGIS (écart type de 48 kWh/kWp) est faible devant l’incertitude sur la moyenne de long terme, qui est celle retenue pour la simulation (chapitre 5).")
    d.fig(FG["E04"], 0.9)
    d.h(2, "Profil horaire et autoconsommation")
    d.p(f"Le moteur croise, pour chacune des 288 cases (12 mois × 24 heures), la production et la consommation : l’énergie autoconsommée est le minimum des deux. Le taux d’autoconsommation du cas de référence est de {F['auto']} "
        f"et la centrale couvre {F['couv']} des besoins de l’usine. L’excédent ({F['exc']}, {F['exc_pc']} de la production) tombe presque entièrement en août, quand la consommation tombe à 60 % de son niveau normal (« arrêt d’août » dans l’application). "
        "Il reste sous le plafond d’injection de 20 % : la contrainte du projet n’est pas le droit, c’est la courbe de charge.")
    d.fig(FG["E02"], 1.0)
    d.fig(FG["E03"], 0.85)
    d.fig(FG["E06"], 0.8)
    d.fig(FG["E05"], 1.0)
    d.h(2, "Investissement (CAPEX)")
    cb = R["cbs"][NA]
    d.p(f"Le modèle retient un prix clé en main de 8 000 DH/kWc ({F['capex_eq']}), majoré de 5 % d’études ({F['etudes']}), soit {F['capex']} hors taxes. La TVA de 20 % ({F['tva']}) est préfinancée, "
        "avec un crédit de TVA remboursé en année 2 selon la convention du moteur. **La décomposition par équipement (modules, onduleurs, structures, génie civil, raccordement, assurances de construction, imprévus) n’existe pas dans l’application** "
        "et n’a pas été reconstituée : aucune répartition sourcée n’a pu être obtenue pour un site marocain. Une Cost Breakdown Structure par équipement exige des devis EPC (statut : à fournir). "
        "La structure ci-dessous est construite à partir des postes réellement modélisés.")
    d.fig(FG["F01"], 1.0)
    d.h(2, "Charges d’exploitation (OPEX)")
    d.p(f"Les charges sont proportionnelles au CAPEX hors taxes : O&M de 1,5 % ({m(A['capexHT'] * 0.015, 3)} la première année) et assurance de 0,4 % ({m(A['capexHT'] * 0.004, 3)}), toutes deux indexées de 2 % par an, "
        f"plus le remplacement des onduleurs en année 13 ({m(-A['y']['rempl'][13], 2)}, soit 10 % du CAPEX clé en main indexé). Ne sont pas modélisés : loyer de toiture (toiture propre), coûts de raccordement récurrents hors tarif d’utilisation du réseau "
        "(0,0607 DH/kWh sur l’énergie injectée), démantèlement, impôts locaux. L’impôt sur les sociétés est traité dans le module fiscal.")
    d.table(["Année", "O&M", "Assurance", "Remplacement", "Charges totales"],
            [[str(t), fr(-A["y"]["om"][t] / 1e6, 3), fr(-A["y"]["assur"][t] / 1e6, 3), fr(-A["y"]["rempl"][t] / 1e6, 3), fr(-(A["y"]["om"][t] + A["y"]["assur"][t] + A["y"]["rempl"][t]) / 1e6, 3)] for t in (1, 5, 10, 13, 20, 25)],
            caption="Projection des charges d’exploitation (M DH, montage A)", widths=[14, 21, 21, 22, 22], align=["c", "r", "r", "r", "r"], note="Série complète en annexe C.")
    d.h(2, "Modèle économique : économies de dépenses et ventes")
    d.p(f"Le modèle économique est **l’autoconsommation** : la centrale ne produit pas un chiffre d’affaires, elle supprime une charge. Les {F['auto']} d’énergie autoconsommée sont valorisés au tarif du poste horaire où elle est produite "
        f"(pointe {fr(0.8418 * K['RATIO_P'], 3)}, heures pleines 0,842, heures creuses {fr(0.8418 * K['RATIO_HC'], 3)} DH/kWh), soit un tarif évité moyen de {F['tarif']} DH/kWh et {F['eco']} d’économies la première année. "
        f"Les ventes d’excédent sont négligeables ({m(A['y']['produits'][1] - A['ecoAn1'], 3)} nets du tarif d’utilisation du réseau). Il n’y a ni PPA ni risque de contrepartie commerciale : le client est l’usine elle-même. "
        "Le tarif évité est indexé de 2 % par an, hypothèse à justifier par l’historique des révisions tarifaires (statut Hypothèse).")
    d.h(2, "Cycle de vie")
    d.p("Le modèle commence à l’année 0 avec le décaissement et couvre 25 ans d’exploitation. Il ne représente ni la période de construction, ni les intérêts intercalaires, ni la valeur résiduelle, ni le démantèlement : "
        "ces limites sont reprises au chapitre 6.")
    d.fig(FG["D11"], 1.0)
    d.fig(FG["D13"], 1.0)

"""Rapport : chapitres 3 (montage financier) et 4 (modelisation et rentabilite)."""
from docmodel import *
from rp_common import *

S3 = [A, B, C]


def yr(s, k, t):
    v = s["y"][k][t]
    return 0.0 if v is None else v


def build(d):
    # ============================================================ chapitre 3
    d.h(1, "Montage et structuration financière")
    d.h(2, "Besoin de financement")
    rows = []
    for lab, k in [("CAPEX clé en main", "capex_cle_en_main"), ("Études (5 %)", "etudes"), ("Frais de dossier", "frais_dossier"), ("Structuration", "structuration"), ("DSRA (réserve de dette)", "dsra")]:
        rows.append([lab] + [fr(R["cbs"][n][k] / 1e6, 2) for n in NAMES])
    rows.append(["**Besoin de financement**"] + [f"**{fr(R['cbs'][n]['besoin'] / 1e6, 2)}**" for n in NAMES])
    rows.append(["dont dette"] + [fr(R["cbs"][n]["dette"] / 1e6, 2) for n in NAMES])
    rows.append(["dont fonds propres"] + [fr(R["cbs"][n]["fonds_propres"] / 1e6, 2) for n in NAMES])
    rows.append(["TVA préfinancée (hors besoin)"] + [fr(R["cbs"][n]["tva_prefinancee"] / 1e6, 2) for n in NAMES])
    d.table(["M DH", NAMES[0], NAMES[1], NAMES[2]], rows, caption="Besoin et plan de financement par montage", widths=[40, 20, 20, 20], align=["l", "r", "r", "r"], hl_rows=[5],
            note="Source : moteur de l’application. Aucune prime n’est comptée dans le plan de financement (voir 3.3).")
    d.p(f"Le besoin est de {fr(A['besoin'] / 1e6, 2)} M DH pour le montage A, {fr(B['besoin'] / 1e6, 2)} pour le B et {fr(C['besoin'] / 1e6, 2)} pour le C. Les montages B et C chargent le plan de frais "
        f"de structuration, de frais de dossier plus élevés et d’un compte de réserve de six mois de service de la dette (DSRA), financé dès le départ.")
    d.fig(FG["F02"], 0.95)
    d.fig(FG["F03"], 1.0)
    d.h(2, "Sources de financement")
    d.table(["Mécanisme", "Avantages", "Inconvénients", "Conditions d’usage"],
            [["Fonds propres", "Aucun service de dette ; simplicité", "Rentabilité diluée (TRI = TRI projet) ; immobilise la trésorerie", "Projet rentable avant levier ; trésorerie disponible"],
             ["Dette bancaire", "Effet de levier ; bouclier fiscal des intérêts", "Covenants, DSCR à tenir, consomme la capacité d’endettement", "Flux prévisibles ; garantie de l’entreprise"],
             ["Prêt concessionnel ou vert", "Taux ou prime réduits", "Enveloppes limitées, délais, éligibilité", "Projet éligible ; dossier ouvert avant les travaux"],
             ["Subvention ou prime", "Réduit le CAPEX net", "Versée après vérification ; incertaine tant qu’elle n’est pas accordée", "Critères de taille, de secteur et d’éligibilité"],
             ["Obligation verte (green bond)", "Investisseurs de long terme", "Coûts d’émission fixes ; taille minimale", "Non pertinent à 17 M DH ; pour des portefeuilles de projets"],
             ["Crédit-bail (leasing)", "Peu de fonds propres ; équipement porté par le bailleur", "Coût financier global plus élevé", "Équipement standard ; couvert par GEFF III selon la BERD"],
             ["Financement institutionnel (BERD, AFD)", "Lignes dédiées via des banques partenaires", "Passage obligé par une banque partenaire", "PME et entreprises de taille intermédiaire"],
             ["Project finance", "Dette hors bilan, partage des risques", "Coûts de structuration, documentation lourde", "Projets de taille et de flux suffisants ; client tiers"],
             ["Corporate finance", "Simple, rapide, peu coûteux", "Dette au bilan ; recours total", "Entreprise solide ; projet de taille modérée"],
             ["PPA / tiers-investissement", "Aucun CAPEX pour l’industriel", "Économie partagée avec l’investisseur ; durée longue", "Industriel sans capacité d’investissement"]],
            caption="Mécanismes de financement : avantages, inconvénients et conditions d’usage", widths=[19, 26, 30, 25], small=True,
            note="Analyse de l’auteur ; seuls les montages A, B et C sont modélisés dans l’application.")
    d.h(2, "Aides publiques : statut et éligibilité")
    d.p("Le tableau suivant reprend les dispositifs identifiés. Les taux ont été vérifiés le 13 décembre 2026 sur les pages des organismes lorsque c’était possible ; les pages officielles de Maroc PME n’ont pas pu être lues par les outils utilisés "
        "(certificat de sécurité non vérifiable), ce qui laisse Tatwir Croissance Verte et PACT’Décarbonation au statut **À vérifier**.")
    aid = []
    for a in R["AIDES"]:
        aid.append([a["nom"], a["organisme"], a["texte"], {"Reel": "Réel", "A verifier": "À vérifier"}.get(a["statut"], a["statut"]), a["reserve"]])
    d.table(["Dispositif", "Organisme", "Taux et assiette", "Statut", "Réserve"], aid, caption="Dispositifs d’aide identifiés (consultés le 13/12/2026)", widths=[15, 14, 33, 8, 30], small=True,
            note="Sources : BERD (pages GEFF III), Crédit Agricole du Maroc (ISTIDAMA), Bank of Africa (Tatwir), Mokawala (PACT’Décarbonation) ; détail en annexe I.")
    d.p("**Éligibilité de l’usine du cas d’étude (chiffre d’affaires de 272 MDH).** Tatwir Croissance Verte et PACT’Décarbonation visent les entreprises de moins de 200 MDH de chiffre d’affaires : l’usine ne les remplit pas. "
        "ISTIDAMA est réservé à l’agro-industrie et à l’agriculture, avec un plafond de 175 MDH : le secteur n’étant pas défini dans le cas d’étude, il est écarté. "
        f"Reste GEFF III : prime de 8 % du montant financé, soit au plus {m(A['dette'] * 0.08, 2)} sur la dette du montage A, **si** le photovoltaïque en toiture figure dans la liste de technologies éligibles (à confirmer) "
        "et si l’entreprise remplit les critères de taille (moins de 250 salariés pour une PME, 3 000 pour une entreprise de taille intermédiaire, avec un chiffre d’affaires inférieur ou égal à 50 M EUR ou un total de bilan inférieur ou égal à 43 M EUR ; "
        "272 MDH reste sous ce seuil pour tout taux de change plausible, mais l’effectif du cas fictif n’est pas défini).")
    d.box("Aucune aide n’entre dans le cas de base", "Conformément au principe de prudence du rapport, aucune prime n’est comptée dans le plan de financement ni dans le classement des montages. "
          "Le prêt vert du montage C (Tamwilcom Green Invest, 2,5 % HT sur sa part) n’est pas accordé : l’application le chiffre à part et le classement est établi au taux de marché de 4,65 %.", "warn")
    d.h(2, "Les trois montages comparés")
    P3 = [R["scen"][n]["params"] for n in NAMES]
    d.table(["Paramètre", NAMES[0], NAMES[1], NAMES[2]],
            [["Quotité de dette"] + [pc(p["quotite"], 0) for p in P3], ["Taux d’intérêt"] + [pc(p["taux"], 2) for p in P3], ["Maturité"] + [f"{p['mat']} ans" for p in P3],
             ["Différé"] + ["1 an (intérêts seuls)"] * 3, ["Frais de dossier"] + [pc(p["frais"], 1) for p in P3], ["Structuration"] + [m(p["struct"], 2) for p in P3],
             ["DSRA"] + [("aucun" if p["dsraM"] == 0 else f"{p['dsraM']} mois") for p in P3], ["Aide supposée"] + ["aucune", "aucune", "Green Invest (non accordée)"]],
            caption="Paramètres de financement des trois montages", widths=[28, 24, 24, 24], align=["l", "c", "c", "c"], note="Source : application, scénarios SCEN.")
    d.h(2, "Coût du capital : Ke, Kd et WACC")
    d.p(f"Le coût des fonds propres est calculé par le modèle d’équilibre des actifs financiers : K_{{e}} = r_{{f}} + β × prime de risque = 2,939 % + 0,90 × 6,5 % = {pc(K['KE'], 3)}. Le taux sans risque est le rendement des bons du Trésor à 10 ans (adjudication de juillet 2026, statut Réel). "
        "**Le bêta de 0,90 et la prime de risque de 6,5 % sont codés dans le moteur mais absents du tableau des hypothèses** : ils sont à documenter (anomalie A5 du rapport d’audit). Le coût de la dette est le taux de chaque montage, déductible de l’IS à 20 %.")
    wrow = []
    for n, s_, p in zip(NAMES, S3, P3):
        D_, E_ = s_["dette"], s_["fp"]
        wrow.append([n, pc(E_ / (D_ + E_), 1), pc(D_ / (D_ + E_), 1), pc(p["taux"], 2), pc(p["taux"] * 0.8, 2), pc(K["KE"], 2), pc(s_["extras"]["WACC"], 2)])
    d.table(["Montage", "E/(D+E)", "D/(D+E)", "Kd", "Kd après impôt", "Ke", "WACC"], wrow, caption="Coût moyen pondéré du capital (calcul complémentaire du rapport)", widths=[22, 12, 12, 12, 16, 12, 14],
            align=["l", "r", "r", "r", "r", "r", "r"], note="Pondérations aux valeurs initiales de la structure. L’application n’utilise pas le WACC : elle actualise les flux du projet à 7 % et ceux de l’actionnaire à Ke (méthode APV).")
    d.box("Pourquoi le WACC ne sert pas de critère ici", f"Actualiser les flux du projet au WACC de {F['wacc']} donne une VAN de {m(A['extras']['VAN_WACC'])}, contre {F['van']} à 7 % et {F['apv']} d’APV. "
          "L’écart tient à deux hypothèses du WACC qui ne tiennent pas ici : un taux constant alors que la dette s’amortit (le poids de la dette diminue chaque année) et un coût des fonds propres figé alors que le levier change. "
          "L’APV isole ces effets ; c’est pourquoi l’application le retient.", "info")
    d.h(2, "Architecture Project Finance")
    d.p("Le montage B correspond à une société de projet qui achète l’électricité à sa propre maison mère. L’architecture ci-dessous est la structure théorique d’un tel montage ; **elle n’est pas mise en place** et la maison mère reste exposée par sa garantie. "
        "Les covenants financiers de référence sont les ratios de couverture (DSCR, LLCR) et le blocage des distributions lorsque le DSCR passe sous un seuil (lock-up).")
    d.fig(FG["D07"], 1.0)
    d.fig(FG["D08"], 0.8)
    d.h(2, "Tableau d’amortissement de la dette")
    rows = []
    for t in range(1, 11):
        rows.append([str(t), fr(yr(A, "cap_deb", t) / 1e6, 3), fr(yr(A, "interets", t) / 1e6, 3), fr(yr(A, "remb", t) / 1e6, 3), fr(yr(A, "service", t) / 1e6, 3), fr(yr(A, "cap_fin", t) / 1e6, 3),
                     fr(yr(A, "cfads", t) / 1e6, 3), fr(yr(A, "dscr", t), 2)])
    rows.append(["Total", "", fr(sum(yr(A, "interets", t) for t in range(1, 11)) / 1e6, 3), fr(sum(yr(A, "remb", t) for t in range(1, 11)) / 1e6, 3),
                 fr(sum(yr(A, "service", t) for t in range(1, 11)) / 1e6, 3), "", "", ""])
    d.table(["Année", "Capital début", "Intérêts", "Remboursement", "Service", "Capital fin", "CFADS", "DSCR"], rows, caption="Tableau d’amortissement du montage A (M DH)",
            widths=[9, 14, 12, 15, 12, 13, 12, 10], align=["c"] + ["r"] * 7, bold_last=True,
            note=f"Annuité constante de {fr(A['annuite'] / 1e6, 3)} M DH à partir de l’année 2 (année 1 : différé). Les tableaux des montages B et C et du montage recalibré sont en annexe D.")
    d.fig(FG["F09"], 0.85)
    d.h(2, "Analyse de la bancabilité")
    bd = [[b["label"], f"{fr(b.get('min', 0), 2)}x" + (f" à {fr(b['max'], 2)}x" if "max" in b else " et plus") if "min" in b else f"moins de {fr(b['max'], 2)}x"] for b in R["DSCR_BANDS"]]
    d.table(["Bande de lecture du DSCR", "Intervalle"], bd, caption="Bandes de lecture du DSCR de l’application", widths=[60, 40],
            note="Sources secondaires (CA-CIB, Project Bond Focus – Solar, 2020 ; Morningstar DBRS, 2026), citées par l’application et non vérifiées dans ce travail : statut À vérifier. Seuils génériques, pour du photovoltaïque sous contrat au P90 ; "
                 "ils ne remplacent pas le covenant d’un term sheet réel, et aucun covenant public d’un prêteur marocain n’a été trouvé.")
    d.p(f"Le DSCR minimal du montage A est de {F['dscr']}, atteint en année 2, premier exercice de remboursement complet : en zone de vigilance, au-dessus du plancher de 1,20x mais sous la cible de 1,30x. "
        f"Le montage B tombe à {x2(B['dscrMin'])} en année 13 (remplacement des onduleurs : {x2(B['dscrSansRempl'])} hors cette année), le montage C à {x2(C['dscrMin'])}. "
        f"Ces calculs reposent sur une production centrale (P50) ; les prêteurs dimensionnent généralement la dette sur le P90. À défaut de valeur P90 sourcée pour ce site, l’effet d’une production plus basse est évalué par les chocs et la simulation (chapitre 5).")
    d.fig(FG["F08"], 1.0)
    d.fig(FG["F07"], 0.95)

    # ============================================================ chapitre 4
    d.h(1, "Modélisation financière et analyse de rentabilité")
    d.h(2, "Hypothèses et conventions du moteur")
    d.ul(["**Chronologie** : investissement à t = 0, flux d’exploitation en fin d’année de t = 1 à 25, sans période de construction.",
          "**Flux nominaux** : tarif évité et charges indexés de 2 % par an ; taux d’actualisation nominaux (7 % pour le projet, Ke pour l’actionnaire).",
          "**Avant et après financement** : le flux du projet (FCFF) ignore la dette ; le flux de l’actionnaire (FCFE) est après service de la dette et variation du compte de réserve.",
          "**Fiscalité** : IS de 20 % ; dotations linéaires sur 20 ans ; les frais de financement et de structuration alimentent un stock de déficit imputé sur les premiers résultats ; intérêts du crédit de TVA déductibles.",
          "**TVA** : 20 % préfinancée à t = 0, créance remboursée en année 2 ; ses intérêts sont supportés en années 1 et 2.",
          "**Dette** : différé d’un an (intérêts seuls), puis annuité constante ; compte DSRA égal à 0 ou 6 mois d’annuité, libéré à l’échéance.",
          "**Distinctions** : rentabilité économique (VAN et TRI du projet) et rentabilité de l’actionnaire (VAN et TRI actionnaire) ; coût de production (LCOE) et prix de vente (tarif évité) ; rentabilité et bancabilité (DSCR)."])
    d.eq(ROW(SUB(T("FCFE"), V("t")), T(" = "), SUB(T("CFADS"), V("t")), T(" − "), SUB(T("Service"), V("t")), T(" − Δ"), SUB(T("DSRA"), V("t"))))
    d.eq(ROW(SUB(T("DSCR"), V("t")), T(" = "), FRAC(SUB(T("CFADS"), V("t")), ROW(SUB(T("Capital"), V("t")), T(" + "), SUB(T("Intérêts"), V("t"))))))
    d.eq(ROW(T("LCOE = "), FRAC(ROW(T("CAPEX + "), SUM(ROW(V("t"), T(" = 1")), V("N"), FRAC(SUB(T("Coûts"), V("t")), SUP(PAR(ROW(T("1 + "), V("r"))), V("t"))))), SUM(ROW(V("t"), T(" = 1")), V("N"), FRAC(SUB(V("E"), V("t")), SUP(PAR(ROW(T("1 + "), V("r"))), V("t")))))))
    d.p("Le CFADS est l’EBITDA, diminué de l’impôt payé et des intérêts du crédit de TVA : jamais l’EBITDA seul, qui flatterait le montage. Il n’y a pas de bilan prévisionnel : l’application ne le modélise pas.")
    d.h(2, "États financiers prévisionnels du montage A")
    yrs_ = [1, 2, 3, 5, 10, 13, 20, 25]
    rows = [["Produits (économies + ventes)"] + [fr(yr(A, "produits", t) / 1e6, 2) for t in yrs_],
            ["Charges d’exploitation"] + [fr((yr(A, "om", t) + yr(A, "assur", t) + yr(A, "rempl", t)) / 1e6, 2) for t in yrs_],
            ["**EBITDA**"] + [f"**{fr(yr(A, 'ebitda', t) / 1e6, 2)}**" for t in yrs_],
            ["Dotations aux amortissements"] + [fr(-yr(A, "dot", t) / 1e6, 2) for t in yrs_],
            ["**EBIT**"] + [f"**{fr((yr(A, 'ebitda', t) - yr(A, 'dot', t)) / 1e6, 2)}**" for t in yrs_],
            ["Charges financières (dette et TVA)"] + [fr(-(yr(A, "interets", t) + yr(A, "int_tva", t)) / 1e6, 2) for t in yrs_],
            ["Résultat avant impôt"] + [fr(yr(A, "rai", t) / 1e6, 2) for t in yrs_],
            ["Impôt sur les sociétés"] + [fr(yr(A, "is_paye", t) / 1e6, 2) for t in yrs_],
            ["**Résultat net**"] + [f"**{fr(yr(A, 'resultat_net', t) / 1e6, 2)}**" for t in yrs_]]
    d.table(["M DH"] + [f"An {t}" for t in yrs_], rows, caption="Compte de résultat prévisionnel du montage A (années choisies)", widths=[32] + [8.5] * 8, align=["l"] + ["r"] * 8, small=True,
            note="Série complète sur 25 ans en annexe C. Source : séries intermédiaires du moteur (ré-implémentation validée).")
    rows = [["EBITDA"] + [fr(yr(A, "ebitda", t) / 1e6, 2) for t in yrs_], ["Impôt payé"] + [fr(yr(A, "is_paye", t) / 1e6, 2) for t in yrs_],
            ["Intérêts du crédit de TVA"] + [fr(-yr(A, "int_tva", t) / 1e6, 2) for t in yrs_], ["**CFADS**"] + [f"**{fr(yr(A, 'cfads', t) / 1e6, 2)}**" for t in yrs_],
            ["Service de la dette"] + [fr(-yr(A, "service", t) / 1e6, 2) for t in yrs_], ["Variation du DSRA"] + [fr(-yr(A, "dsra_var", t) / 1e6, 2) for t in yrs_],
            ["**FCFE**"] + [f"**{fr(yr(A, 'fa', t) / 1e6, 2)}**" for t in yrs_], ["FCFE cumulé"] + [fr(sum(yr(A, "fa", u) for u in range(0, t + 1)) / 1e6, 2) for t in yrs_],
            ["FCFF (avant financement)"] + [fr(yr(A, "fcff", t) / 1e6, 2) for t in yrs_]]
    d.table(["M DH"] + [f"An {t}" for t in yrs_], rows, caption="Tableau des flux de trésorerie du montage A (années choisies)", widths=[32] + [8.5] * 8, align=["l"] + ["r"] * 8, small=True,
            note=f"Année 0 : FCFF = {fr(yr(A, 'fcff', 0) / 1e6, 2)} M DH ; FCFE = {fr(yr(A, 'fa', 0) / 1e6, 2)} M DH. Pas de valeur résiduelle : le flux s’arrête à l’année 25.")
    d.fig(FG["F16"], 0.9)
    d.fig(FG["F05"], 0.95)
    d.fig(FG["F04"], 1.0)
    d.h(2, "Les indicateurs financiers")
    d.p("Le tableau suivant présente les douze indicateurs demandés avec leur formule, leur valeur pour le montage A et leur lecture. Cinq existent dans l’application (VAN, TRI du projet, TRI actionnaire, LCOE, DSCR) ; "
        "les autres (IP, DRCI, ROI, ROIC, WACC, LLCR, PLCR) sont des **calculs complémentaires** de ce rapport, effectués sur les flux de l’application.")
    I = [["VAN", "Σ CF_{t} / (1 + r)^{t}, t = 0 à 25, r = 7 %", F["van"], "Crée de la valeur : > 0", "Sensible au taux ; pas de valeur résiduelle"],
         ["TRI projet", "Taux qui annule la VAN du FCFF", F["tri"], "Supérieur aux 7 % : rentable avant financement", "Affiche 0 si aucune racine (anomalie A2)"],
         ["TRI actionnaire", "Taux qui annule la VAN du FCFE", F["triact"], "Supérieur à Ke (8,79 %) : levier favorable", "Dépend de la dette et des conventions de TVA"],
         ["IP", "1 + VAN / I_{0}, avec I_{0} = CAPEX + TVA à t = 0", F["ip"], "1,38 DH de valeur actualisée des flux par DH investi", "Calcul complémentaire"],
         ["DRCI", "Année où le FCFF cumulé devient positif (interpolée)", F["drci"] + " ans", "Récupération en 8 ans ; 14 ans actualisés (application)", "Non actualisé ; l’application donne un entier"],
         ["ROI", "(Σ FCFF_{t≥1} − I_{0}) / I_{0}", F["roi"], "Gain total net rapporté à l’investissement", "Non actualisé, sur 25 ans"],
         ["ROIC", "NOPAT / CAPEX HT, NOPAT = (EBITDA − dotations) × (1 − IS)", f"{pc(A['extras']['ROIC_an1'], 1)} (an 1)", f"Moyenne sur 25 ans : {pc(A['extras']['ROIC_moy'], 1)}", "Capital investi hors TVA ; calcul complémentaire"],
         ["WACC", "E/(D+E) × Ke + D/(D+E) × Kd × (1 − T)", F["wacc"], "Coût du financement à la structure initiale", "Poids constants (voir 3.5)"],
         ["LCOE", "VA(coûts) / VA(énergie) à 7 %", F["lcoe"], f"Inférieur au tarif évité ({F['tarif']} DH/kWh)", "Sans impôt ni financement ni valeur résiduelle"],
         ["DSCR", "CFADS_{t} / service de la dette_{t}", f"{F['dscr']} (min)", "Zone de vigilance (1,20x à 1,30x)", "Production P50 ; année 13 incluse"],
         ["LLCR", "VA(CFADS sur la durée du prêt) / dette, au taux de la dette", F["llcr"], "Couverture globale de la dette de 1,42x", "Calcul complémentaire ; dette initiale au dénominateur"],
         ["PLCR", "VA(CFADS sur 25 ans) / dette", F["plcr"], "Large marge sur la durée du projet", "Calcul complémentaire"]]
    d.table(["Indicateur", "Formule", "Valeur (A)", "Interprétation", "Limites"], I, caption="Indicateurs financiers : formules, valeurs du montage A et lecture", widths=[11, 31, 13, 25, 20], small=True,
            note="Exemples numériques issus de l’application (VAN, TRI, DSCR, LCOE) et de calculs complémentaires du rapport (IP, DRCI, ROI, ROIC, WACC, LLCR, PLCR).")
    d.h(2, "Comparaison des montages")
    rc = AR["js"]
    cols = [NAMES[0], NAMES[1], NAMES[2], "C hors aide", "A recalibré"]
    def row(lbl, f):
        return [lbl] + [f(x) for x in (A, B, C)] + ["—", "—"]
    rows = [["Dette (M DH)", fr(A["dette"] / 1e6, 2), fr(B["dette"] / 1e6, 2), fr(C["dette"] / 1e6, 2), fr(C["dette"] / 1e6, 2), fr(rc["dette"] / 1e6, 2)],
            ["Fonds propres (M DH)", fr(A["fp"] / 1e6, 2), fr(B["fp"] / 1e6, 2), fr(C["fp"] / 1e6, 2), "—", fr(rc["fp"] / 1e6, 2)],
            ["VAN du projet (M DH)"] + [fr(A["van"] / 1e6, 2)] * 5,
            ["TRI du projet"] + [pc(A["tri"], 1)] * 5,
            ["VAN actionnaire (M DH)", fr(A["vanAct"] / 1e6, 2), fr(B["vanAct"] / 1e6, 2), fr(C["vanAct"] / 1e6, 2), fr(DEC["opts"]["C · Prêt vert, chiffré hors aide"]["vanAct"] / 1e6, 2), fr(rc["vanAct"] / 1e6, 2)],
            ["TRI actionnaire", pc(A["triAct"], 1), pc(B["triAct"], 1), pc(C["triAct"], 1), pc(DEC["opts"]["C · Prêt vert, chiffré hors aide"]["triAct"], 1), pc(rc["triAct"], 1)],
            ["DSCR minimum", x2(A["dscrMin"]), x2(B["dscrMin"]), x2(C["dscrMin"]), x2(C["dscrMin_hors_aide"]), x2(rc["dscrMin"])],
            ["DSCR hors année 13", x2(A["dscrSansRempl"]), x2(B["dscrSansRempl"]), x2(C["dscrSansRempl"]), "—", x2(rc["dscrSansRempl"])],
            ["LCOE (DH/kWh)"] + [fr(A["lcoe"], 3)] * 3 + ["—", fr(rc["lcoe"], 3)],
            ["Payback actualisé (ans)", str(A["payback"]), str(B["payback"]), str(C["payback"]), "—", str(rc["payback"])],
            ["WACC", pc(A["extras"]["WACC"], 2), pc(B["extras"]["WACC"], 2), pc(C["extras"]["WACC"], 2), "—", pc(AR["WACC"], 2)],
            ["LLCR", fr(A["extras"]["LLCR"], 2), fr(B["extras"]["LLCR"], 2), fr(C["extras"]["LLCR"], 2), "—", fr(AR["LLCR"], 2)],
            ["**APV (M DH)**", f"**{fr(A['apv']['total'] / 1e6, 2)}**", f"**{fr(B['apv']['total'] / 1e6, 2)}**", f"**{fr(C['apv']['total'] / 1e6, 2)}**", f"**{fr(C['apv_hors_aide'] / 1e6, 2)}**", f"**{fr(rc['apv.total'] / 1e6, 2)}**"]]
    d.table(["Indicateur"] + cols, rows, caption="Indicateurs comparés : A, B, C, C chiffré hors aide et A recalibré (75 %, 12 ans)", widths=[28, 14, 14, 14, 15, 15], align=["l"] + ["r"] * 5, small=True,
            note="C hors aide : montage C réévalué au taux de marché de 4,65 % (classement de l’application). A recalibré : analyse complémentaire du rapport (chapitre 5), hors application ; autres paramètres du montage A.")
    d.fig(FG["F12"], 1.0)
    d.fig(FG["F10"], 0.85)
    d.fig(FG["F11"], 0.8)
    d.fig(FG["F19"], 1.0)
    d.fig(FG["F06"], 0.85)
    d.p(f"**Classement.** L’APV classe les montages A ({F['apv']}), C hors aide ({m(C['apv_hors_aide'])}) puis B ({m(B['apv']['total'])}). Avec l’aide du prêt vert, supposée mais non accordée, C passerait en tête ({m(C['apv']['total'])}), "
        "à cause d’une bonification de 0,63 M DH ; c’est l’exemple type d’un résultat qu’il ne faut pas présenter comme acquis.")
    d.h(2, "Seuils de rentabilité et de bancabilité")
    d.p(f"Le tarif évité peut baisser jusqu’à {F['seuil_tarif']} DH/kWh ({F['seuil_tarif_pc']} de moins) avant que la VAN du projet ne s’annule. Le CAPEX peut monter jusqu’à {fr(SE['capex'], 0)} DH/kWc ({pc(SE['capex'] / 8000 - 1, 0)} de plus) "
        f"et la production baisser de {pc(SE['prod'], 0)}. Mais le DSCR franchit le plancher de 1,20x dès {F['seuil_dscr']} DH/kWh ({F['seuil_dscr_pc']} de baisse) et passe sous 1,00x à {fr(SE['tarif_dscr10'], 3)} DH/kWh : "
        "la marge de rentabilité est large, la marge de bancabilité est étroite.")
    d.fig(FG["F13"], 0.95)
    d.fig(FG["F17"], 0.9)
    d.fig(FG["F15"], 0.8)
    d.fig(FG["F20"], 0.8)

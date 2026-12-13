"""Registre des risques (analyse qualitative). Les notes de probabilite (P) et d'impact (I), de 1 a 5, sont
une EVALUATION DE L'AUTEUR du rapport, non issue du modele : elles sont a valider par l'equipe.
Le champ 'lien_modele' renvoie a la mesure quantitative correspondante calculee par le moteur (voir chapitre 5)."""

CATEGORIES = ["Financier", "Technique", "Commercial", "Réglementaire et environnemental"]

REGISTRE = [
    # id, categorie, risque, P, I, mitigation, P_res, I_res, lien_modele
    ("F1", "Financier", "Hausse des taux d’intérêt", 3, 2, "Taux fixe ou swap de taux ; part de la dette à taux variable plafonnée", 2, 2, "tornade : taux +300 pb"),
    ("F2", "Financier", "Inflation des charges d’exploitation", 3, 3, "Contrat O&M indexé et plafonné ; indexation du tarif évité de 2 % par an", 2, 3, "tornade : O&M +50 %"),
    ("F3", "Financier", "Risque de change sur les équipements importés", 3, 3, "Contrat EPC en dirhams ou couverture à terme ; non modélisé", 2, 3, "non modélisé"),
    ("F4", "Financier", "Dépassement du CAPEX", 3, 3, "EPC clé en main à prix ferme ; réserve pour imprévus ; appels d’offres concurrentiels", 2, 3, "tornade : CAPEX +25 %"),
    ("F5", "Financier", "Couverture insuffisante du service de la dette (creux d’année 2)", 4, 4, "Annuité allégée en années 2 et 3 ; sculpting ; DSRA ; covenant négocié", 3, 3, "DSCR min, bandes sourcées"),
    ("F6", "Financier", "Risque de refinancement", 1, 3, "Dette soldée en 10 ans pour la durée de vie de 25 ans : pas de refinancement nécessaire (montage A)", 1, 3, "plan d’amortissement"),
    ("F7", "Financier", "Défaut de l’emprunteur", 2, 5, "Garanties de la maison mère ; covenants ; réserve de service de la dette", 1, 5, "DSCR, LLCR"),
    ("T1", "Technique", "Dégradation accélérée des modules", 2, 3, "Garantie de performance du fabricant ; contrôle annuel de la production", 2, 2, "sensibilité : dégradation 0,8 %/an"),
    ("T2", "Technique", "Panne ou remplacement anticipé des onduleurs", 4, 3, "Contrat O&M avec disponibilité garantie ; réserve de remplacement ; année 13 provisionnée", 3, 2, "creux de DSCR de l’année 13"),
    ("T3", "Technique", "Sous-performance énergétique (production inférieure au P50)", 3, 4, "Simulation PVGIS du site ; garantie de performance ratio ; dimensionnement de la dette sur le P90", 2, 4, "tornade : production −10 % ; Monte Carlo"),
    ("T4", "Technique", "Indisponibilité des équipements", 2, 3, "Pièces de rechange ; contrat O&M avec pénalités", 2, 2, "non modélisé"),
    ("T5", "Technique", "Retards de construction", 3, 3, "Pénalités de retard dans le contrat EPC ; planning de raccordement anticipé", 2, 3, "non modélisé (pas de période de construction)"),
    ("C1", "Commercial", "Baisse du tarif de l’électricité évitée", 3, 4, "Contrat à tarif indexé ; seuil de rupture connu ; veille réglementaire", 3, 3, "seuil de rupture du tarif"),
    ("C2", "Commercial", "Arrêt d’activité de l’usine (client unique et sponsor)", 2, 5, "Garantie de la maison mère ; clause de rachat ; assurance perte d’exploitation", 2, 4, "autoconsommation 97 %"),
    ("C3", "Commercial", "Variation de la demande (profil de charge)", 3, 3, "Dimensionnement près de l’optimum ; vente de l’excédent plafonnée à 20 %", 2, 3, "dimensionnement optimal"),
    ("G1", "Réglementaire et environnemental", "Évolution du cadre réglementaire (plafond d’injection, rachat)", 3, 2, "L’excédent représente moins de 3 % de la production : exposition faible", 3, 1, "part de l’excédent"),
    ("G2", "Réglementaire et environnemental", "Délais ou contraintes de raccordement", 3, 3, "Demande d’accord de raccordement déposée avant la commande ; suivi avec la SRM", 2, 3, "non modélisé"),
    ("G3", "Réglementaire et environnemental", "Modification de la fiscalité (impôt sur les sociétés)", 2, 3, "Clause de revue ; sensibilité du bouclier fiscal", 2, 2, "bouclier fiscal de l’APV"),
    ("G4", "Réglementaire et environnemental", "Conditions climatiques extrêmes (grêle, vent)", 2, 3, "Assurance tous risques chantier puis exploitation ; certification des structures", 1, 3, "non modélisé"),
    ("G5", "Réglementaire et environnemental", "Aide publique non accordée (prêt Green Invest)", 4, 2, "Classement des montages hors aide ; montage A autonome", 3, 1, "APV hors aide"),
]


def niveau(score):
    if score >= 15:
        return "Critique"
    if score >= 8:
        return "Élevé"
    if score >= 4:
        return "Modéré"
    return "Faible"


def lignes():
    out = []
    for i, c, r, p, im, m, pr, ir, lien in REGISTRE:
        out.append(dict(id=i, categorie=c, risque=r, P=p, I=im, crit=p * im, niveau=niveau(p * im), mitigation=m,
                        P_res=pr, I_res=ir, crit_res=pr * ir, niveau_res=niveau(pr * ir), lien=lien))
    return out

"""Matrice d'audit et liste des anomalies, partagees par le rapport et le rapport d'audit autonome."""
import numpy as np
from rp_common import *


def audit_rows():
    ind = {i["scenario"]: i for i in VAL["independants"]}["A"]
    kwc, ps, pr = 2000, 1950, 0.82
    exp_prod = kwc * ps * pr * (1 - K["PERTE1"])
    exp_capex = kwc * 8000 * (1 + K["ETUDES"])
    n2 = A["params"]["mat"] - A["params"]["diff"]
    exp_ann = A["dette"] * A["taux"] / (1 - (1 + A["taux"]) ** (-n2))
    exp_auto = float(np.sum(E["heat_auto"]))
    js = A["js_apv"]
    exp_apv = js["base"] + js["bouclier"] + js["bonif"] + js["prime"] + js["frais"]
    chk = R["seuils"]["tarif_js_check"]
    cl = " > ".join(NAMES[i["i"]].split(" · ")[0] for i in R["classement"])
    ok = "Validé"
    n = lambda v: fr(v, 0)
    rows = [
        ["Énergie", "Production de l’année 1", "P × Y × PR × (1 − 1,5 %)", n(exp_prod) + " kWh", n(A["prodAn1"]) + " kWh", ok],
        ["Énergie", "Autoconsommation", "min(production, consommation) par case 12 × 24", n(exp_auto) + " kWh", n(A["autoT"]) + " kWh", ok],
        ["Énergie", "Valorisation par poste horaire", "énergie × tarif du poste × (1 − choc)", "recalcul Python : " + m(A["ecoAn1"], 4), m(A["ecoAn1"], 4), ok],
        ["Investissement", "CAPEX hors taxes", "P × CAPEX × (1 + 5 %)", n(exp_capex) + " DH", n(A["capexHT"]) + " DH", ok],
        ["Dette", "Annuité constante", "D × t / (1 − (1 + t)^{−n})", n(exp_ann) + " DH", n(A["annuite"]) + " DH", ok],
        ["Dette", "Amortissement", "Σ remboursements = dette ; capital final = 0", "0 DH d’écart", "0 DH d’écart", ok],
        ["Fiscalité", "IS, report de déficit, TVA", "recalcul Python selon la convention du moteur", "écart < 1e-8", "voir A11 (TVA)", "Validé avec réserve"],
        ["Flux", "FCFF, CFADS, FCFE", "CFADS − service − ΔDSRA = FCFE", "0 DH d’écart", "0 DH d’écart", ok],
        ["Indicateurs", "VAN du projet", "Σ FCFF / 1,07^{t}", fr(ind["van"][1], 2), fr(ind["van"][0], 2), ok],
        ["Indicateurs", "TRI du projet", "racine de la VAN (brentq)", pc(ind["tri"][1], 4), pc(ind["tri"][0], 4), ok + " ; A2 si aucune racine"],
        ["Indicateurs", "VAN et TRI actionnaire", "Σ FCFE / (1 + Ke)^{t}", fr(ind["vanAct"][1], 2), fr(ind["vanAct"][0], 2), ok],
        ["Indicateurs", "DSCR minimum", "min des CFADS / service", fr(ind["dscrMin"][1], 6), fr(ind["dscrMin"][0], 6), ok],
        ["Indicateurs", "LCOE", "VA(coûts) / VA(énergie)", fr(ind["lcoe"][1], 6), fr(ind["lcoe"][0], 6), ok],
        ["Indicateurs", "Payback actualisé", "dernière année de cumul actualisé négatif + 1", str(int(ind["payback"][1])) + " ans", str(int(ind["payback"][0])) + " ans", ok + " (entier)"],
        ["Indicateurs", "APV", "VAN + bouclier + bonification + prime − frais", m(exp_apv, 4), m(A["apv"]["total"], 4), ok + " ; A1 latent"],
        ["Classement", "APV hors aide non accordée", "réévaluation au taux de marché puis tri", "A > C > B", cl, ok],
        ["Verdict", "Bandes du DSCR", "tests aux bornes (0,99 ; 1,00 ; 1,199 ; 1,20 ; 1,299 ; 1,30 ; 1,40 ; 3)", "8 bandes attendues", "8 sur 8", ok],
        ["Seuils", "Tarif de rupture (dichotomie)", "tarif tel que VAN = 0", "VAN = 0", f"VAN = {fr(chk['van'], 2)} DH au seuil {fr(R['seuils']['tarif'], 4)} DH/kWh", ok],
        ["Sensibilité", "Tornade (5 variables)", "VAN actionnaire aux bornes", "ordre du recalcul Python", "ordre identique", ok],
        ["Simulation", "Monte Carlo de l’application", "2 000 tirages uniformes, Math.random", f"plan symétrique reproduit : P50 {fr(PL['application']['stats']['van']['p50'] / 1e6, 2)} M DH", SH["14"]["statistiques_affichees"], "Testé (non reproductible)"],
        ["Diagnostic", "Calcul et éligibilité aux aides", "moteur + critères publiés", "3 profils d’entreprise", "3 profils testés", ok],
        ["Interface", "Thème clair / sombre, impression de la fiche", "captures et PDF", "rendu lisible", "rendu lisible", ok],
        ["Interface", "Copie du tableau, navigation clavier", "presse-papiers, flèches", "—", "—", "Non testé"],
    ]
    return rows


def anomalies():
    a1 = [x for x in VAL["anomalies"] if x["id"] == "A1"][1]
    return [
        ["A1", f"Une prime est comptée deux fois dans le flux actionnaire de l’année 0 (fp = besoin − dette − prime, puis flux = −fp + prime). Test : prime de 500 000 DH → apport de {fr(a1['fa0_moteur'], 0)} DH au lieu de {fr(a1['fa0_attendu'], 0)} DH.",
         "Aucun aujourd’hui (prime = 0 dans les trois montages)", "Faible (latent)", "Écrire flux = −fp, sans « + prime »"],
        ["A2", "Le TRI s’affiche 0 % quand aucune racine n’existe. Test : tarif de 0,05 DH/kWh → VAN de −20,9 M DH et TRI affiché 0,0 %.", "Valeur trompeuse dans les cas extrêmes", "Moyenne", "Renvoyer « indisponible » plutôt que 0"],
        ["A3", f"Le DSCR minimal du montage B ({x2(B['dscrMin'])}) vient de la seule année 13 ; hors remplacement des onduleurs il est de {x2(B['dscrSansRempl'])}.", "Lecture à expliquer (comportement correct)", "Observation", "Afficher le DSCR hors année 13 (déjà le cas)"],
        ["A4", "Le moteur renvoie une valeur non finie si le paramètre `chocom` est omis.", "Aucun dans l’interface (toujours renseigné)", "Faible", "Valeur par défaut 0 dans le moteur"],
        ["A5", "Le bêta (0,90) et la prime de risque (6,5 %) sont codés dans le moteur mais absents du tableau des hypothèses.", "Ke de 8,789 % non traçable", "Moyenne", "**Documentée le 15/12/2026** (commit `4ca26c7`) : deux lignes ajoutées au tableau des hypothèses, avec repères Damodaran (janvier 2026). Valeurs 0,90 et 6,5 % inchangées ; bêta à justifier (Hamada à 70 % de dette : 1,3 à 1,6)"],
        ["A6", "Le fichier « autonome » `dist/site.html` charge ses polices depuis Google Fonts.", "Typographie dégradée sans Internet ; calcul intact", "Moyenne", "Polices système ou embarquées"],
        ["A7", "La simulation de Monte Carlo intégrée utilise `Math.random`, 2 000 tirages et des lois uniformes symétriques.", "Valeurs non reproductibles ; ne reflète pas les asymétries de coûts", "Moyenne", "Graine fixe, 10 000 tirages, lois justifiées"],
        ["A8", "Le profil de consommation est décrit comme un « arrêt d’août » alors que la consommation est de 60 % du niveau normal.", "Libellé inexact", "Faible", "Reformuler : consommation réduite"],
        ["A9", "Le recalcul complet prend en médiane 25 à 35 ms, avec des pics d’environ 70 ms dominés par la recherche des seuils de rupture (≈ 50 ms). Mesures du 09/11/2026.", "Fluidité correcte ; pics perceptibles sur machine lente", "Faible", "Différer le calcul des seuils"],
        ["A10", "`test.mjs` contient des chemins Linux et ne lance pas la construction.", "Test non exécutable sous Windows", "Moyenne", "Réécriture multiplateforme"],
        ["A11", "Le crédit de TVA de 3,36 M DH est préfinancé 2 ans : ses intérêts sont dans les CFADS, mais son principal n’apparaît dans aucune dette ni dans les fonds propres.", "Besoin de financement sous-estimé de 3,36 M DH pendant 2 ans", "Moyenne", "Modéliser un crédit relais"],
        ["A12", "Des textes statiques de la section Soutenance contredisent les calculs : « le risque est bancaire, pas économique » (la VAN du projet est négative sous le stress) et une demande de covenant à 1,15x, sous le plancher de 1,20x cité.", "Discours incohérent avec les chiffres", "Moyenne", "**Corrigée le 13/12/2026** (commit `7a9d904`) : diapositive 11 reformulée (VAN du projet et DSCR sous stress) et question 4 recalée sur le plancher de 1,20x ; chiffres calculés par le moteur"],
    ]

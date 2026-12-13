"""Faits communs du rapport et de la presentation : tout chiffre vient de out/results.json (source unique)."""
import json
from pathlib import Path
import numpy as np
from viz_common import R, NAMES, fr, mdh, pc, OUT

NA, NB, NC = NAMES
A, B, C = (R["scen"][n] for n in NAMES)
K = R["K"]
E = R["energie"]
MC = R["mc"]
MCA = MC["res"][NA]
PL = MC["plans_A"]
AR = R["A_recal"]
ES = R["esg"]
PV = R["pvgis"]
SE = R["seuils"]
FG = {f["id"]: f for f in json.loads((OUT / "figures.json").read_text(encoding="utf-8"))}
SHOTS = json.loads((OUT.parent.parent / "Photovoltaic_Project_Finance" / "04_Application_Screenshots" / "legendes_captures.json").read_text(encoding="utf-8"))
SH = {s["fichier"][:2]: s for s in SHOTS}            # '01' -> specification de capture
VAL = json.loads((OUT / "validation.json").read_text(encoding="utf-8"))
DEC = json.loads((OUT / "decision.json").read_text(encoding="utf-8"))
DATE = "13 décembre 2026"


def y(s, k, t=None):
    arr = R["scen"][s]["y"][k]
    return arr if t is None else arr[t]


def m(x, d=2):
    """millions de DH formates"""
    return fr(x / 1e6, d) + " M DH"


def sci(v, fr_=True):
    mant, e = f"{v:.1e}".split("e")
    return (mant.replace(".", ",") if fr_ else mant) + " × 10^{" + str(int(e)).replace("-", "−") + "}"


def x2(v):
    return fr(v, 2) + "x"


# valeurs frequemment citees
F = dict(
    prod=fr(E["prod_an1"] / 1e3, 0) + " MWh", prod_kwc=fr(E["yield_kwh_kwc"], 0), auto=pc(A["tauxAuto"], 1), couv=pc(A["couverture"], 1),
    exc=fr(E["excT"] / 1e3, 0) + " MWh", exc_pc=pc(E["excT"] / E["prod_an1"], 1), tarif=fr(A["tarifMoyen"], 3), eco=m(A["ecoAn1"]),
    capex=m(A["capexHT"]), capex_eq=m(A["capexEq"]), etudes=m(A["capexHT"] - A["capexEq"]), tva=m(A["tva"]), dette=m(A["dette"]), fp=m(A["fp"]),
    ann=m(A["annuite"]), van=m(A["van"], 3), tri=pc(A["tri"], 1), vanact=m(A["vanAct"]), triact=pc(A["triAct"], 1), dscr=x2(A["dscrMin"]), lcoe=fr(A["lcoe"], 3) + " DH/kWh",
    apv=m(A["apv"]["total"]), apvh=m(A["apv_hors_aide"]), ip=fr(A["extras"]["IP"], 2), roi=pc(A["extras"]["ROI"], 0), wacc=pc(A["extras"]["WACC"], 2),
    llcr=fr(A["extras"]["LLCR"], 2), plcr=fr(A["extras"]["PLCR"], 2), drci=fr(A["extras"]["DRCI"], 1), pay=A["payback"],
    seuil_tarif=fr(SE["tarif"], 4), seuil_tarif_pc=pc(1 - SE["tarif"] / 0.8418, 1), seuil_dscr=fr(SE["tarif_dscr12"], 3), seuil_dscr_pc=pc(1 - SE["tarif_dscr12"] / 0.8418, 1),
    mc_p50=m(MCA["stats"]["van"]["p50"]), mc_p5=m(MCA["stats"]["van"]["p5"]), mc_p95=m(MCA["stats"]["van"]["p95"]), mc_neg=pc(MCA["p_van_neg"], 1),
    mc_d120=pc(MCA["p_dscr_lt_120"], 0), mc_d1=pc(MCA["p_dscr_lt_1"], 0),
    rc_van=m(AR["js"]["vanAct"]), rc_tri=pc(AR["js"]["triAct"], 1), rc_dscr=x2(AR["js"]["dscrMin"]), rc_d120=pc(AR["mc"]["p_dscr_lt_120"], 0), rc_d1=pc(AR["mc"]["p_dscr_lt_1"], 0),
    co2=fr(ES["central"]["avoided_total_t"], 0), co2net=fr(ES["central"]["net_t"], 0), co2an1=fr(ES["central"]["avoided_an1_t"], 0),
)

ACR = [("APV", "Adjusted Present Value (valeur actuelle nette ajustée)"), ("BERD", "Banque européenne pour la reconstruction et le développement"),
       ("CAPEX", "Capital expenditure (dépenses d’investissement)"), ("CBS", "Cost Breakdown Structure"), ("CFADS", "Cash Flow Available for Debt Service"),
       ("DRCI", "Délai de récupération du capital investi"), ("DSCR", "Debt Service Coverage Ratio"), ("DSRA", "Debt Service Reserve Account"),
       ("EPC", "Engineering, Procurement and Construction"), ("ESG", "Environnemental, social et de gouvernance"), ("FCFE", "Free Cash Flow to Equity"),
       ("FCFF", "Free Cash Flow to Firm"), ("GEFF", "Green Economy Financing Facility"), ("IP", "Indice de profitabilité"), ("IS", "Impôt sur les sociétés"),
       ("LCOE", "Levelized Cost of Electricity"), ("LLCR", "Loan Life Coverage Ratio"), ("MT", "Moyenne tension"), ("O&M", "Operation and Maintenance"),
       ("OPEX", "Operating expenditure (charges d’exploitation)"), ("PLCR", "Project Life Coverage Ratio"), ("PPA", "Power Purchase Agreement"),
       ("PR", "Performance Ratio"), ("PVGIS", "Photovoltaic Geographical Information System"), ("ROI / ROIC", "Return on Investment / on Invested Capital"),
       ("SPV", "Special Purpose Vehicle (société de projet)"), ("SRM", "Société régionale multiservices"), ("TRI", "Taux de rentabilité interne"),
       ("TVA", "Taxe sur la valeur ajoutée"), ("VAN", "Valeur actuelle nette"), ("WACC", "Weighted Average Cost of Capital (coût moyen pondéré du capital)")]

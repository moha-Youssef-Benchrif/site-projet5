"""Calcule TOUS les chiffres des livrables a partir du moteur de l'application -> out/results.json.

Source unique de verite : le moteur JS (pont jsengine) pour les indicateurs ; la re-implementation
Python validee (pyengine, ecart < 1e-8) pour les series intermediaires et les recherches de seuils.
Les analyses complementaires (WACC, IP, LLCR, Monte Carlo 10 000, Pareto...) sont calculees ici
et ne figurent PAS dans l'application : le rapport le dit.
"""
import json
import copy
from pathlib import Path
import numpy as np
from scipy import stats, optimize
import jsengine as J
import pyengine as P

OUT = Path(__file__).resolve().parent / "out"
C = J.constants()
P.load(C)
K, SCEN, PROD, CONS = C["K"], C["SCEN"], np.array(C["PROD"]), np.array(C["CONS"])
N = K["N"]
BASE = dict(J.BASE)
NAMES = ["A · Corporate", "B · SPV", "C · Prêt vert"]
R = {"K": K, "BASE": BASE, "SCEN": SCEN, "DSCR_BANDS": C["DSCR_BANDS"], "AIDES": C["AIDES"], "HYPO": C["HYPO"]}


def fl(x):
    if isinstance(x, (np.floating, np.integer)):
        return float(x)
    if isinstance(x, np.ndarray):
        return [fl(v) for v in x.tolist()]
    if isinstance(x, dict):
        return {k: fl(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [fl(v) for v in x]
    return x


def sc_of(i, over=None, hors_aide=False):
    s = {**SCEN[i], **(over or {})}
    if hors_aide and s.get("aide") and not s["aide"]["accordee"]:
        s["taux"] = K["TAUX_MARCHE"]
    return s


def port(p, i, over=None, hors_aide=False):
    return P.engine({**BASE, **p}, sc_of(i, over, hors_aide))


def jbatch(ps, i, over=None, fields=None):
    return J.batch([{"p": {**BASE, **p}, "sc": {"index": i, "over": over or {}}} for p in ps], fields)


# ------------------------------------------------------------------ 1. base A/B/C
def extras(r, sc):
    y = {k: np.array([v if v is not None else np.nan for v in vals], dtype=float) for k, vals in r["y"].items()}
    fcff, fa, df = y["fcff"], y["fa"], y["df"]
    i0 = -fcff[0]
    nopat = (y["ebitda"] - y["dot"]) * (1 - K["IS"])
    cum = np.cumsum(fcff)
    drci = None
    for t in range(1, N + 1):
        if cum[t] >= 0 > cum[t - 1]:
            drci = t - 1 + (-cum[t - 1]) / (cum[t] - cum[t - 1])
            break
    d, e = r["dette"], r["fp"]
    taux = r["taux"]
    wacc = (e / (d + e)) * K["KE"] + (d / (d + e)) * taux * (1 - K["IS"]) if d + e > 0 else K["KE"]
    van_wacc = float(np.sum(fcff / (1 + wacc) ** np.arange(N + 1)))
    mat = sc["mat"]
    t_ = np.arange(1, N + 1)
    cf = y["cfads"][1:]
    llcr = float(np.sum(cf[:mat] / (1 + taux) ** t_[:mat]) / d) if d > 0 else None
    plcr = float(np.sum(cf / (1 + taux) ** t_) / d) if d > 0 else None
    cumfa = np.cumsum(fa)
    return dict(I0=i0, IP=(r["van"] + i0) / i0, ROI=(np.sum(fcff[1:]) - i0) / i0,
                ROIC_an1=nopat[1] / r["capexHT"], ROIC_moy=float(np.mean(nopat[1:])) / r["capexHT"],
                DRCI=drci, WACC=wacc, VAN_WACC=van_wacc, LLCR=llcr, PLCR=plcr,
                tresorerie_cum_fin=float(cumfa[-1]), tresorerie_cum_min=float(cumfa.min()),
                fcff_cum=cum, fcfe_cum=cumfa)


R["scen"] = {}
for i, nm in enumerate(NAMES):
    r = port({}, i)
    jr = J.batch([{"p": BASE, "sc": {"index": i}}])[0]
    assert abs(jr["van"] - r["van"]) < 1e-3 and abs(jr["dscrMin"] - r["dscrMin"]) < 1e-9     # garde-fou
    rh = port({}, i, hors_aide=True)
    ex = extras(r, SCEN[i])
    R["scen"][nm] = dict(
        idx=i, params=SCEN[i], js_apv=jr["apv"], van=jr["van"], vanAct=jr["vanAct"], tri=jr["tri"], triAct=jr["triAct"],
        dscrMin=jr["dscrMin"], dscrSansRempl=jr["dscrSansRempl"], lcoe=jr["lcoe"], payback=jr["payback"],
        capexHT=jr["capexHT"], capexEq=r["capexEq"], tva=r["tva"], dette=jr["dette"], fp=jr["fp"], besoin=r["besoin"],
        frais=r["frais"], dsra=r["dsra"], annuite=jr["annuite"], taux=jr["taux"], prodAn1=jr["prodAn1"], autoT=jr["autoT"],
        excT=jr["excT"], inject=jr["inject"], tauxAuto=jr["tauxAuto"], couverture=jr["couverture"], ecoAn1=jr["ecoAn1"],
        tarifMoyen=jr["tarifMoyen"], apv=jr["apv"], apv_hors_aide=rh["apv"]["total"], van_hors_aide=rh["van"],
        dscrMin_hors_aide=rh["dscrMin"], triAct_hors_aide=rh["triAct"], taux_hors_aide=rh["taux"],
        extras=fl(ex), y=fl({k: v for k, v in r["y"].items()}), auto=r["auto"], exc=r["exc"])
R["classement"] = J.classement()

# ------------------------------------------------------------------ 2. energie
yA = R["scen"][NAMES[0]]
prod_an1 = yA["prodAn1"]
pm = PROD * prod_an1                      # kWh par mois (m) et heure (h) : une "heure type" cumulee sur le mois
cm = CONS * BASE["conso"]
am = np.minimum(pm, cm)
mois = ["janv", "févr", "mars", "avr", "mai", "juin", "juil", "août", "sept", "oct", "nov", "déc"]
R["energie"] = dict(mois=mois, prod_m=fl(pm.sum(1)), cons_m=fl(cm.sum(1)), auto_m=fl(am.sum(1)), exc_m=fl((pm - am).sum(1)),
                    heat_prod=fl(pm), heat_cons=fl(cm), heat_auto=fl(am), heat_exc=fl(pm - am),
                    prod_an1=prod_an1, conso=BASE["conso"], autoT=yA["autoT"], inject=yA["inject"], excT=yA["excT"],
                    perdu=yA["excT"] - yA["inject"], poste_auto=yA["auto"], poste_exc=yA["exc"],
                    yield_kwh_kwc=prod_an1 / BASE["kwc"],
                    degr=[prod_an1 * (1 - K["DEGR"]) ** (t - 1) for t in range(1, N + 1)],
                    facteur_charge=prod_an1 / (BASE["kwc"] * 8760))
# comparaison PVGIS (donnees externes, Tanger)
pv = json.load(open(OUT / "pvgis" / "PVcalc.json", encoding="utf-8"))
mr = json.load(open(OUT / "pvgis" / "MRcalc.json", encoding="utf-8"))
R["pvgis"] = dict(E_y=pv["outputs"]["totals"]["fixed"]["E_y"], Hi_y=pv["outputs"]["totals"]["fixed"]["H(i)_y"],
                  SD_y=pv["outputs"]["totals"]["fixed"]["SD_y"], l_total=pv["outputs"]["totals"]["fixed"]["l_total"],
                  E_m=[m["E_m"] for m in pv["outputs"]["monthly"]["fixed"]], inputs=pv["inputs"],
                  H_hor_m=[m["H(h)_m"] for m in mr["outputs"]["monthly"]] if "monthly" in mr["outputs"] else None)
R["energie"]["model_kwh_kwc_m"] = fl(pm.sum(1) / BASE["kwc"])

# ------------------------------------------------------------------ 3. sensibilites (tornade) et seuils
TORN = [("Prix de l’électricité", "choct", 0.30, -0.20), ("Production", "chocp", 0.20, -0.10),
        ("CAPEX", "chocc", -0.10, 0.25), ("Taux d’intérêt", "choci", -0.01, 0.03), ("O&M", "chocom", -0.20, 0.50)]
base_a = port({}, 0)
tor = []
for lbl, key, good, bad in TORN:
    g = port({key: good}, 0)
    b = port({key: bad}, 0)
    tor.append(dict(var=lbl, key=key, good=good, bad=bad, van_base=base_a["van"], vanAct_base=base_a["vanAct"],
                    van_good=g["van"], van_bad=b["van"], vanAct_good=g["vanAct"], vanAct_bad=b["vanAct"],
                    dscr_good=g["dscrMin"], dscr_bad=b["dscrMin"]))
# degradation : constante du moteur -> surcharge de K dans la re-implementation validee
K0 = K["DEGR"]
dg = {}
for d in (0.003, 0.005, 0.008):
    K["DEGR"] = d
    r = P.engine(BASE, SCEN[0])
    dg[d] = dict(van=r["van"], vanAct=r["vanAct"], dscrMin=r["dscrMin"], lcoe=r["lcoe"])
K["DEGR"] = K0
tor.append(dict(var="Dégradation annuelle", key="degr", good=0.003, bad=0.008, van_base=base_a["van"], vanAct_base=base_a["vanAct"],
                van_good=dg[0.003]["van"], van_bad=dg[0.008]["van"], vanAct_good=dg[0.003]["vanAct"], vanAct_bad=dg[0.008]["vanAct"],
                dscr_good=dg[0.003]["dscrMin"], dscr_bad=dg[0.008]["dscrMin"]))
R["tornade"] = tor
# araignee : variation relative de -30 % a +30 % de chaque variable (VAN actionnaire)
spider = {}
fr = np.linspace(-0.30, 0.30, 13)
for lbl, key, _, _ in TORN:
    ps = []
    for f in fr:
        v = {"choct": -f, "chocp": -f, "chocc": f, "choci": f * 0.1, "chocom": f}[key]   # taux : +-30 % -> +-3 pts
        ps.append({key: float(v)})
    out = jbatch(ps, 0, fields=["van", "vanAct", "dscrMin"])
    spider[lbl] = dict(f=fl(fr), van=[o["van"] for o in out], vanAct=[o["vanAct"] for o in out], dscr=[o["dscrMin"] for o in out])
R["araignee"] = spider


def bisect(fun, lo, hi, n=80):
    flo = fun(lo)
    for _ in range(n):
        m = (lo + hi) / 2
        if (fun(m) > 0) == (flo > 0):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


seuils = dict(
    tarif=bisect(lambda x: port({"tarif": x}, 0)["van"], 0.15, 0.8418),
    capex=bisect(lambda x: port({"capex": x}, 0)["van"], 8000, 30000),
    prod=bisect(lambda x: port({"chocp": x}, 0)["van"], 0.0, 0.95),
    tarif_vanAct=bisect(lambda x: port({"tarif": x}, 0)["vanAct"], 0.15, 0.8418),
    tarif_dscr12=bisect(lambda x: port({"tarif": x}, 0)["dscrMin"] - 1.2, 0.3, 0.8418),
    tarif_dscr10=bisect(lambda x: port({"tarif": x}, 0)["dscrMin"] - 1.0, 0.3, 0.8418))
for k_, v_ in list(seuils.items()):                      # verification croisee par le moteur JS
    key = {"tarif": "tarif", "capex": "capex", "prod": "chocp", "tarif_vanAct": "tarif", "tarif_dscr12": "tarif", "tarif_dscr10": "tarif"}[k_]
    js = jbatch([{key: v_}], 0, fields=["van", "vanAct", "dscrMin"])[0]
    seuils[k_ + "_js_check"] = {"van": js["van"], "vanAct": js["vanAct"], "dscrMin": js["dscrMin"]}
R["seuils"] = seuils

# VAN vs tarif / vs puissance / courbe VAN-taux d'actualisation
tarifs = np.linspace(0.45, 1.1, 27)
out = jbatch([{"tarif": float(t)} for t in tarifs], 0, fields=["van", "vanAct", "dscrMin", "lcoe"])
R["van_tarif"] = dict(x=fl(tarifs), van=[o["van"] for o in out], vanAct=[o["vanAct"] for o in out], dscr=[o["dscrMin"] for o in out])
kw = np.arange(500, 4001, 100)
out = jbatch([{"kwc": float(k)} for k in kw], 0, fields=["van", "vanAct", "dscrMin", "lcoe", "tauxAuto", "tri"])
R["van_kwc"] = dict(x=fl(kw), van=[o["van"] for o in out], vanAct=[o["vanAct"] for o in out], dscr=[o["dscrMin"] for o in out],
                    lcoe=[o["lcoe"] for o in out], tauxAuto=[o["tauxAuto"] for o in out], tri=[o["tri"] for o in out])
rates = np.linspace(0.0, 0.25, 51)
fcA = np.array(R["scen"][NAMES[0]]["y"]["fcff"])
R["van_taux"] = dict(x=fl(rates), A=[float(np.sum(fcA / (1 + r_) ** np.arange(N + 1))) for r_ in rates],
                     B=[float(np.sum(np.array(R["scen"][NAMES[1]]["y"]["fcff"]) / (1 + r_) ** np.arange(N + 1))) for r_ in rates])
R["van_taux"]["tri_A"] = R["scen"][NAMES[0]]["tri"]
# seuil de rentabilite : annee de VAN cumulee nulle
# ------------------------------------------------------------------ 4. scenarios pessimiste / central / optimiste
CAS = {"Pessimiste": dict(chocp=0.08, choct=0.15, chocc=0.12, choci=0.01, chocom=0.20),
       "Central": dict(),
       "Optimiste": dict(chocp=-0.08, choct=-0.15, chocc=-0.12, choci=-0.01, chocom=-0.10)}
R["cas_def"] = CAS
R["cas"] = {}
for cn, ov in CAS.items():
    R["cas"][cn] = {}
    for i, nm in enumerate(NAMES):
        r = port(ov, i, hors_aide=False)
        ex = extras(r, SCEN[i])
        R["cas"][cn][nm] = dict(van=r["van"], vanAct=r["vanAct"], tri=r["tri"], triAct=r["triAct"], lcoe=r["lcoe"],
                                dscrMin=r["dscrMin"], payback=r["payback"], tresorerie_cum_fin=ex["tresorerie_cum_fin"],
                                DRCI=ex["DRCI"], apv=r["apv"]["total"], capexHT=r["capexHT"], fa=fl(r["y"]["fa"]))

# ------------------------------------------------------------------ 5. structure financiere : quotite x maturite
qs = np.round(np.arange(0.0, 0.901, 0.05), 3)
ms = np.arange(5, 21)
items = [(float(q), int(m)) for q in qs for m in ms]
out = J.batch([{"p": BASE, "sc": {"index": 0, "over": {"quotite": q, "mat": m}}} for q, m in items],
              ["van", "vanAct", "tri", "triAct", "dscrMin", "dscrSansRempl", "lcoe", "dette", "fp"])
grid = dict(q=fl(qs), m=fl(ms), triAct=[], vanAct=[], dscrMin=[], dscrSans=[])
idx = 0
for q in qs:
    ra, rb, rc, rd = [], [], [], []
    for m in ms:
        o = out[idx]
        idx += 1
        ra.append(o["triAct"]); rb.append(o["vanAct"]); rc.append(o["dscrMin"] if o["dette"] > 0 else None); rd.append(o["dscrSansRempl"] if o["dette"] > 0 else None)
    grid["triAct"].append(ra); grid["vanAct"].append(rb); grid["dscrMin"].append(rc); grid["dscrSans"].append(rd)
R["grille_structure"] = grid
# contrainte DSCR >= 1,30 (bande « conforme » du site) / >= 1,20 (plancher)
feas = {}
for thr in (1.20, 1.30):
    best = None
    for qi, q in enumerate(qs):
        for mi, m in enumerate(ms):
            d = grid["dscrMin"][qi][mi]
            if d is None or d < thr:
                continue
            v = grid["vanAct"][qi][mi]
            if best is None or v > best["vanAct"]:
                best = dict(q=float(q), m=int(m), vanAct=v, triAct=grid["triAct"][qi][mi], dscrMin=d)
    feas[str(thr)] = best
R["optimum_structure"] = feas
# front de Pareto (max TRI actionnaire, max DSCR min) sur la grille
pts = [(grid["triAct"][qi][mi], grid["dscrMin"][qi][mi], float(q), int(m)) for qi, q in enumerate(qs) for mi, m in enumerate(ms)
       if grid["dscrMin"][qi][mi] is not None and q > 0]
front = [p for p in pts if not any((o[0] >= p[0] and o[1] >= p[1]) and (o[0] > p[0] or o[1] > p[1]) for o in pts)]
front.sort(key=lambda p: p[1])
R["pareto"] = dict(points=[dict(triAct=a, dscr=b, q=c, m=d) for a, b, c, d in pts], front=[dict(triAct=a, dscr=b, q=c, m=d) for a, b, c, d in front])
# surface VAN projet : puissance x CAPEX
kws, cps = np.arange(500, 4001, 250), np.arange(5000, 12001, 500)
out = J.batch([{"p": {**BASE, "kwc": float(k_), "capex": float(c_)}, "sc": {"index": 0}} for k_ in kws for c_ in cps], ["van"])
R["surface_van"] = dict(kwc=fl(kws), capex=fl(cps), van=[[out[i * len(cps) + j]["van"] for j in range(len(cps))] for i in range(len(kws))])
# matrice production x tarif (VAN actionnaire)
fp_, ft_ = np.linspace(-0.2, 0.2, 9), np.linspace(-0.3, 0.3, 9)
out = J.batch([{"p": {**BASE, "chocp": float(-a), "choct": float(-b)}, "sc": {"index": 0}} for a in fp_ for b in ft_], ["vanAct", "dscrMin"])
R["matrice_prod_tarif"] = dict(prod=fl(fp_), tarif=fl(ft_), vanAct=[[out[i * 9 + j]["vanAct"] for j in range(9)] for i in range(9)],
                               dscr=[[out[i * 9 + j]["dscrMin"] for j in range(9)] for i in range(9)])

# (6. Monte Carlo : voir mc.py, qui complete results.json)

# ------------------------------------------------------------------ 7. ESG
EF = dict(central=0.536, haut=0.720, source_central="LowCarbonPower, Maroc, 12 mois avril 2025 – mars 2026 (gCO2eq/kWh, cycle de vie)",
          source_haut="Climate Analytics, référence 2019 du secteur électrique marocain")
PV_LC = dict(bas=0.010, haut=0.036)   # kgCO2e/kWh : NREL 2024, fourchette PV au sol (Etats-Unis)
useful_a1 = yA["autoT"] + yA["inject"]
deg = np.array([(1 - K["DEGR"]) ** (t - 1) for t in range(1, N + 1)])
useful = useful_a1 * deg
esg = dict(EF=EF, PV_LC=PV_LC, useful_an1=useful_a1, useful_total=float(useful.sum()))
for nm, ef in (("central", EF["central"]), ("haut", EF["haut"])):
    av = useful * ef                                            # kgCO2
    lc = float((yA["prodAn1"] * deg).sum() * PV_LC["haut"])      # empreinte de cycle de vie, borne haute
    esg[nm] = dict(avoided_an1_t=float(av[0] / 1000), avoided_total_t=float(av.sum() / 1000), lifecycle_t=lc / 1000,
                   net_t=float((av.sum() - lc) / 1000), payback_carbone_ans=float(lc / av[0]), cumul=fl(np.cumsum(av) / 1000))
esg["equiv_voitures"] = None
R["esg"] = esg

# ------------------------------------------------------------------ 8. dimensionnement du cas du diagnostic : valeurs CBS du modele
cbs = {}
for nm in NAMES:
    s = R["scen"][nm]
    cbs[nm] = dict(capex_cle_en_main=s["capexEq"], etudes=s["capexHT"] - s["capexEq"], tva_prefinancee=s["tva"], frais_dossier=s["frais"],
                   structuration=SCEN[s["idx"]]["struct"], dsra=s["dsra"], besoin=s["besoin"], dette=s["dette"], fonds_propres=s["fp"])
R["cbs"] = cbs
json.dump(fl(R), open(OUT / "results.json", "w", encoding="utf-8"), ensure_ascii=False)
print("results.json :", round((OUT / "results.json").stat().st_size / 1e6, 2), "Mo")
a = R["scen"][NAMES[0]]
print("A : VAN", round(a["van"] / 1e6, 3), "| IP", round(a["extras"]["IP"], 3), "| ROI", round(a["extras"]["ROI"], 2), "| WACC", round(a["extras"]["WACC"] * 100, 2),
      "| VAN@WACC", round(a["extras"]["VAN_WACC"] / 1e6, 2), "| LLCR", round(a["extras"]["LLCR"], 2), "| PLCR", round(a["extras"]["PLCR"], 2),
      "| DRCI", round(a["extras"]["DRCI"], 2))
print("seuils", {k: round(v, 4) for k, v in seuils.items() if not k.endswith("check")})
print("optimum structure", json.dumps(feas))
m = R["mc"]["res"][NAMES[0]]
print("MC A : P(VAN<0)", m["p_van_neg"], "| P5 VAN", round(m["stats"]["van"]["p5"] / 1e6, 2), "| P50", round(m["stats"]["van"]["p50"] / 1e6, 2),
      "| P(DSCR<1,2)", m["p_dscr_lt_120"], "| P(DSCR<1)", m["p_dscr_lt_1"])
print("ESG central :", {k: round(v, 1) for k, v in esg["central"].items() if k != "cumul"})

"""Validation independante du moteur financier. Ecrit out/validation.json (lecture seule sur l'application)."""
import json
import copy
from pathlib import Path
import numpy as np
import jsengine as J
import pyengine as P

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
C = J.constants()
P.load(C)
K, SCEN = C["K"], C["SCEN"]
N = K["N"]
FIELDS = ["prodAn1", "autoT", "excT", "inject", "tauxAuto", "ecoAn1", "tarifMoyen", "capexHT", "dette", "fp", "taux",
          "annuite", "van", "vanAct", "tri", "triAct", "dscrMin", "dscrSansRempl", "lcoe", "payback",
          "apv.base", "apv.bouclier", "apv.bonif", "apv.prime", "apv.frais", "apv.total",
          "y.prod", "y.cfads", "y.service", "y.dscr", "y.ebitda", "y.fcff", "y.fa", "y.interets", "y.df", "y.couts"]


def get(d, path):
    if path in d:                      # le pont renvoie les champs pointes sous forme de cles plates
        return d[path]
    for k in path.split("."):
        d = d[k]
    return d


def relerr(a, b):
    if a is None or b is None:
        return 0.0 if a is None and b is None else float("inf")
    return abs(a - b) / max(1.0, abs(a), abs(b))


def compare(js, py):
    worst = {}
    for f in FIELDS:
        a, b = get(js, f), get(py, f)
        if isinstance(a, list):
            e = max(relerr(x, y) for x, y in zip(a, b))
        else:
            e = relerr(a, b)
        worst[f] = e
    return worst


def run_pair(p, sc):
    js = J.batch([{"p": p, "sc": sc}], FIELDS)[0]
    base_sc = copy.deepcopy(SCEN[sc["index"]]) if "index" in sc else copy.deepcopy(sc)
    base_sc.update(sc.get("over", {}))
    return js, P.engine(p, base_sc)


res = {"cas_nommes": [], "aleatoire": {}, "independants": [], "identites": [], "anomalies": []}

# ---- 1. cas nommes : A/B/C au cas de base et sous le stress de la soutenance -------------------
cases = [("A base", dict(), 0), ("B base", dict(), 1), ("C base", dict(), 2),
         ("A stress -15% prod / -20% tarif", dict(chocp=.15, choct=.20), 0),
         ("B stress", dict(chocp=.15, choct=.20), 1), ("C stress", dict(chocp=.15, choct=.20), 2),
         ("A CAPEX +25 %", dict(chocc=.25), 0), ("A taux +300 pb", dict(choci=.03), 0)]
for name, ov, i in cases:
    p = {**J.BASE, **ov}
    js, py = run_pair(p, {"index": i})
    w = compare(js, py)
    res["cas_nommes"].append(dict(cas=name, max_err=max(w.values()), van_js=js["van"], van_py=py["van"],
                                  dscr_js=js["dscrMin"], dscr_py=py["dscrMin"]))

# ---- 2. 400 configurations aleatoires (graine fixe) ------------------------------------------
rng = np.random.default_rng(20261213)
items, ps, scs = [], [], []
for _ in range(400):
    p = dict(kwc=float(rng.choice(np.arange(500, 4001, 100))), prodspec=float(rng.uniform(1500, 2200)),
             pr=float(rng.uniform(.70, 1.0)), capex=float(rng.uniform(5000, 12000)), conso=float(rng.uniform(3, 20) * 1e6),
             tarif=float(rng.uniform(.6, 1.2)), chocp=float(rng.uniform(-.1, .4)), choct=float(rng.uniform(-.1, .4)),
             chocc=float(rng.uniform(-.1, .4)), choci=float(rng.uniform(0, .04)), chocom=float(rng.uniform(0, .5)))
    sc = dict(rng.choice([0, 1, 2]) and {} or {})
    idx = int(rng.integers(0, 3))
    over = dict(quotite=float(rng.uniform(0, .9)), taux=float(rng.uniform(.02, .08)), mat=int(rng.integers(5, 21)))
    ps.append(p)
    scs.append({"index": idx, "over": over})
js_all = J.batch([{"p": p, "sc": s} for p, s in zip(ps, scs)], FIELDS)
worst_by = {f: 0.0 for f in FIELDS}
worst_case = (0, None)
for p, s, js in zip(ps, scs, js_all):
    sc = {**SCEN[s["index"]], **s["over"]}
    py = P.engine(p, sc)
    w = compare(js, py)
    for f, e in w.items():
        worst_by[f] = max(worst_by[f], e)
    m = max(w.values())
    if m > worst_case[0]:
        worst_case = (m, dict(p=p, sc=s))
res["aleatoire"] = dict(n=len(ps), graine=20261213, erreur_relative_max=max(worst_by.values()),
                        par_champ=worst_by, pire_cas=worst_case[1])

# ---- 3. recalcul independant des indicateurs a partir des flux du moteur ---------------------
for name, i in [("A", 0), ("B", 1), ("C", 2)]:
    p = dict(J.BASE)
    js = J.batch([{"p": p, "sc": {"index": i}}])[0]
    y = js["y"]
    fcff, fa = np.array(y["fcff"]), np.array(y["fa"])
    t = np.arange(N + 1)
    van = float(np.sum(fcff / (1 + K["R"]) ** t))
    van_act = float(np.sum(fa / (1 + K["KE"]) ** t))
    tri = P.irr_brent(list(fcff))
    tri_act = P.irr_brent(list(fa))
    cf, sv = np.array(y["cfads"][1:]), np.array(y["service"][1:])
    dscr = np.where(sv > 1, cf / np.where(sv > 1, sv, 1), np.nan)
    dscr_min = float(np.nanmin(dscr)) if np.isfinite(dscr).any() else 0.0
    prod = np.array(y["prod"][1:])
    df = 1 / (1 + K["R"]) ** t[1:]
    lcoe = (js["capexHT"] + float(np.sum(np.array(y["couts"][1:]) * df))) / float(np.sum(prod * df))
    cum = np.cumsum(fcff / (1 + K["R"]) ** t)
    neg = np.where(cum < 0)[0]
    payback = int(neg.max() + 1) if len(neg) else 0
    res["independants"].append(dict(scenario=name, van=[js["van"], van], vanAct=[js["vanAct"], van_act],
        tri=[js["tri"], tri], triAct=[js["triAct"], tri_act], dscrMin=[js["dscrMin"], dscr_min],
        lcoe=[js["lcoe"], lcoe], payback=[js["payback"], payback],
        ecarts=dict(van=abs(js["van"] - van), vanAct=abs(js["vanAct"] - van_act), tri=abs(js["tri"] - tri),
                    triAct=abs(js["triAct"] - tri_act), dscrMin=abs(js["dscrMin"] - dscr_min),
                    lcoe=abs(js["lcoe"] - lcoe), payback=abs(js["payback"] - payback))))

# ---- 4. identites comptables sur la ré-implementation -----------------------------------------
for name, i in [("A", 0), ("B", 1), ("C", 2)]:
    sc = SCEN[i]
    r = P.engine(J.BASE, sc)
    y = r["y"]
    ident = {}
    ident["somme des remboursements = dette"] = (sum(y["remb"]), r["dette"])
    ident["capital restant dû final = 0"] = (y["cap_fin"][-1], 0.0)
    ident["capex HT = puissance x CAPEX x (1+études)"] = (r["capexHT"], J.BASE["kwc"] * J.BASE["capex"] * (1 + K["ETUDES"]))
    ident["besoin = dette + fonds propres + prime"] = (r["besoin"], r["dette"] + r["fp"] + sc["prime"])
    ident["autoconsommée + excédent = production (énergie)"] = (r["autoT"] + sum(r["exc"].values()), r["prodAn1"])
    ident["max |CFADS − service − ΔDSRA − FCFE|"] = (max(abs(y["cfads"][t] - y["service"][t] - y["dsra_var"][t] - y["fa"][t]) for t in range(1, N + 1)), 0.0)
    ident["max |capital début − remboursement − capital fin|"] = (max(abs(y["cap_deb"][t] - y["remb"][t] - y["cap_fin"][t]) for t in range(1, N + 1)), 0.0)
    ident["service = intérêts + remboursement"] = (max(abs(y["service"][t] - y["interets"][t] - y["remb"][t]) for t in range(1, N + 1)), 0.0)
    ident["Σ dotations = capex HT (20 ans)"] = (sum(y["dot"]), r["capexHT"])
    res["identites"].append(dict(scenario=name, tests={k: dict(valeur=v[0], attendu=v[1], ecart=abs(v[0] - v[1])) for k, v in ident.items()}))

# ---- 5. anomalies verifiees par l'experience -------------------------------------------------
an = []
# A1 : une prime est comptee deux fois dans le flux actionnaire (fa[0] = -fp + prime, fp = besoin - dette - prime)
for prime in (0, 500000):
    r = P.engine(J.BASE, {**SCEN[0], "prime": prime})
    js = J.batch([{"p": J.BASE, "sc": {"index": 0, "over": {"prime": prime}}}], ["y.fa", "fp", "vanAct"])[0]
    an.append(dict(id="A1", prime=prime, fa0_moteur=js["y.fa"][0], fp=js["fp"], fa0_attendu=-(js["fp"]),
                   ecart_fa0=js["y.fa"][0] - (-(js["fp"]))))
# A2 : TRI affiche 0 % quand aucune racine n'existe (tous flux negatifs)
p_dead = {**J.BASE, "tarif": 0.05, "prodspec": 1500}
js = J.batch([{"p": p_dead, "sc": {"index": 0}}], ["tri", "triAct", "van", "vanAct"])[0]
an.append(dict(id="A2", entree="tarif 0,05 DH/kWh, productible 1500", tri=js["tri"], triAct=js["triAct"], van=js["van"],
               tri_brent=P.irr_brent(J.batch([{"p": p_dead, "sc": {"index": 0}}], ["y"])[0]["y"]["fcff"])))
# A3 : DSCR minimum de B = annee 13 (remplacement des onduleurs)
rB = P.engine(J.BASE, SCEN[1])
dB = [(t, v) for t, v in enumerate(rB["y"]["dscr"]) if v is not None]
tmin = min(dB, key=lambda x: x[1])
an.append(dict(id="A3", annee_min=tmin[0], dscr_min=tmin[1], dscr_an12=rB["y"]["dscr"][12], dscr_an14=rB["y"]["dscr"][14]))
# A4 : sensibilite de la valeur 'chocom' non definie dans certains appels -> NaN
try:
    q = {k: v for k, v in J.BASE.items() if k != "chocom"}
    J.batch([{"p": q, "sc": {"index": 0}}], ["van"])
    an.append(dict(id="A4", resultat="aucune erreur"))
except Exception as e:
    an.append(dict(id="A4", resultat="valeur non finie renvoyee si chocom est omis", detail=str(e)[:80]))
res["anomalies"] = an

(OUT / "validation.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print("cas nommes :")
for c in res["cas_nommes"]:
    print(f"  {c['cas']:<34} erreur relative max = {c['max_err']:.2e}")
a = res["aleatoire"]
print(f"aleatoire : {a['n']} configs, erreur relative max = {a['erreur_relative_max']:.2e}")
print("independants (ecarts absolus) :")
for i in res["independants"]:
    print("  ", i["scenario"], {k: f"{v:.2e}" for k, v in i["ecarts"].items()})
print("identites (ecart max) :")
for i in res["identites"]:
    print("  ", i["scenario"], f"{max(t['ecart'] for t in i['tests'].values()):.3e}")
for x in res["anomalies"]:
    print("anomalie", x)

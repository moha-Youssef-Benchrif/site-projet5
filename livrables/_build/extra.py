"""Montage « A recalibre » (quotite 75 %, maturite 12 ans, autres parametres du montage A) : analyse complementaire.
Ce n'est PAS un scenario de l'application : c'est le resultat de l'optimisation sous contrainte DSCR >= 1,30x du rapport.
Ecrit la cle "A_recal" dans out/results.json."""
import json
from pathlib import Path
import numpy as np
from scipy import stats
import jsengine as J
import pyengine as P

OUT = Path(__file__).resolve().parent / "out"
R = json.loads((OUT / "results.json").read_text(encoding="utf-8"))
C = J.constants()
P.load(C)
K = C["K"]
N = K["N"]
OV = dict(quotite=0.75, mat=12)
SC = {**C["SCEN"][0], **OV}
r = P.engine(J.BASE, SC)
js = J.run(sc=0, over=OV, fields=["van", "vanAct", "tri", "triAct", "dscrMin", "dscrSansRempl", "lcoe", "payback", "dette", "fp", "annuite", "apv.total", "capexHT"])
assert abs(js["vanAct"] - r["vanAct"]) < 1e-3 and abs(js["dscrMin"] - r["dscrMin"]) < 1e-9
y = {k: np.array([np.nan if v is None else v for v in vals], dtype=float) for k, vals in r["y"].items()}
d, e, taux = r["dette"], r["fp"], r["taux"]
wacc = e / (d + e) * K["KE"] + d / (d + e) * taux * (1 - K["IS"])
cf = y["cfads"][1:]
t_ = np.arange(1, N + 1)
out = dict(params=OV, js=js, WACC=wacc, LLCR=float(np.sum(cf[:12] / (1 + taux) ** t_[:12]) / d), PLCR=float(np.sum(cf / (1 + taux) ** t_) / d),
           y={k: [None if np.isnan(v) else float(v) for v in vals] for k, vals in y.items()}, dette=d, fp=e, annuite=r["annuite"])
# DSCR sous chocs usuels (une variable a la fois)
sh = {"production −10 %": dict(chocp=0.10), "tarif −10 %": dict(choct=0.10), "CAPEX +10 %": dict(chocc=0.10), "taux +100 pb": dict(choci=0.01), "O&M +20 %": dict(chocom=0.20)}
out["chocs"] = {}
for k, v in sh.items():
    o = J.run(p=v, sc=0, over=OV, fields=["dscrMin", "vanAct"])
    b = J.run(p=v, sc=0, fields=["dscrMin", "vanAct"])
    out["chocs"][k] = dict(recal_dscr=o["dscrMin"], recal_vanAct=o["vanAct"], A_dscr=b["dscrMin"], A_vanAct=b["vanAct"])
# Monte Carlo (plan central identique a mc.py)
SEED, NMC = 20261213, 10000
CORR = np.array([[1, 0, 0, 0, 0], [0, 1, 0, .2, 0], [0, 0, 1, .3, 0], [0, .2, .3, 1, 0], [0, 0, 0, 0, 1]], dtype=float)
plan = R["mc"]["plans"]["central"]
rng = np.random.default_rng(SEED)
u = stats.norm.cdf(rng.multivariate_normal(np.zeros(5), CORR, size=NMC))
tri = lambda uu, a, m, b: stats.triang.ppf(uu, (m - a) / (b - a), loc=a, scale=b - a)
dr = dict(chocp=1 - stats.truncnorm.ppf(u[:, 0], (0.80 - 1) / 0.05, (1.10 - 1) / 0.05, loc=1, scale=0.05), choct=tri(u[:, 1], *plan["tarif"]), chocc=tri(u[:, 2], *plan["capex"]),
          choci=stats.truncnorm.ppf(u[:, 3], (-0.01) / 0.0075, 0.03 / 0.0075, loc=0, scale=0.0075), chocom=tri(u[:, 4], *plan["om"]))
ps = [{**J.BASE, **{k: float(v[j]) for k, v in dr.items()}} for j in range(NMC)]
o = J.batch([{"p": p, "sc": {"index": 0, "over": OV}} for p in ps], ["van", "vanAct", "triAct", "dscrMin"])
col = {k: np.array([x[k] for x in o], dtype=float) for k in ("van", "vanAct", "triAct", "dscrMin")}
out["mc"] = dict(p_van_neg=float(np.mean(col["van"] < 0)), p_vanAct_neg=float(np.mean(col["vanAct"] < 0)), p_dscr_lt_1=float(np.mean(col["dscrMin"] < 1.0)),
                 p_dscr_lt_120=float(np.mean(col["dscrMin"] < 1.2)), p_dscr_lt_130=float(np.mean(col["dscrMin"] < 1.3)),
                 dscr_p5=float(np.percentile(col["dscrMin"], 5)), dscr_p50=float(np.percentile(col["dscrMin"], 50)), dscr_p95=float(np.percentile(col["dscrMin"], 95)),
                 vanAct_p5=float(np.percentile(col["vanAct"], 5)), vanAct_p50=float(np.percentile(col["vanAct"], 50)), triAct_p50=float(np.percentile(col["triAct"], 50)))
R["A_recal"] = out
(OUT / "results.json").write_text(json.dumps(R, ensure_ascii=False), encoding="utf-8")
print("A recalibre : VAN act %.2f M | TRI act %.1f %% | DSCR min %.3f | LLCR %.2f | WACC %.2f %%" % (js["vanAct"] / 1e6, js["triAct"] * 100, js["dscrMin"], out["LLCR"], wacc * 100))
print("MC :", {k: round(v, 3) for k, v in out["mc"].items()})
print("chocs :", {k: (round(v["recal_dscr"], 2), round(v["A_dscr"], 2)) for k, v in out["chocs"].items()})

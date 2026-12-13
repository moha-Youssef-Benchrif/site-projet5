"""Simulation de Monte Carlo : 10 000 tirages reproductibles (graine fixe) sur le moteur de l'application.

Complete out/results.json (cle "mc"). Analyse COMPLEMENTAIRE du rapport : l'application embarque une
simulation a 2 000 tirages uniformes non reproductibles (Math.random) ; celle-ci n'en fait pas partie.
Trois plans de tirage sont compares pour montrer la sensibilite au choix des distributions :
  - "central"  : asymetries moderees (plan de reference du rapport) ;
  - "prudent"  : asymetries marquees (surcouts et baisses de prix plus probables) ;
  - "application" : uniformes symetriques +-8 % / 15 % / 12 % / 1 pt, comme dans l'application.
Les calibrages sont des hypotheses de travail, non etalonnees sur des donnees observees.
"""
import json
from pathlib import Path
import numpy as np
from scipy import stats
import jsengine as J

OUT = Path(__file__).resolve().parent / "out"
R = json.loads((OUT / "results.json").read_text(encoding="utf-8"))
K, SCEN = R["K"], R["SCEN"]
NAMES = ["A · Corporate", "B · SPV", "C · Prêt vert"]
SEED, NMC = 20261213, 10000
MCF = ["van", "vanAct", "tri", "triAct", "lcoe", "dscrMin", "payback"]

CORR = np.array([[1, 0, 0, 0, 0], [0, 1, 0, .2, 0], [0, 0, 1, .3, 0], [0, .2, .3, 1, 0], [0, 0, 0, 0, 1]], dtype=float)
PLANS = {
    "central": dict(tarif=(-0.15, 0.0, 0.20), capex=(-0.05, 0.0, 0.20), om=(-0.10, 0.0, 0.30)),
    "prudent": dict(tarif=(-0.10, 0.0, 0.30), capex=(-0.05, 0.0, 0.30), om=(-0.10, 0.0, 0.40)),
}


def tri(u, a, m, b):
    return stats.triang.ppf(u, (m - a) / (b - a), loc=a, scale=b - a)


def draws(plan, corr, n=NMC, seed=SEED):
    rng = np.random.default_rng(seed)
    u = stats.norm.cdf(rng.multivariate_normal(np.zeros(5), corr, size=n))
    mult = stats.truncnorm.ppf(u[:, 0], (0.80 - 1) / 0.05, (1.10 - 1) / 0.05, loc=1, scale=0.05)
    return dict(chocp=1 - mult, choct=tri(u[:, 1], *plan["tarif"]), chocc=tri(u[:, 2], *plan["capex"]),
                choci=stats.truncnorm.ppf(u[:, 3], (-0.01) / 0.0075, 0.03 / 0.0075, loc=0, scale=0.0075),
                chocom=tri(u[:, 4], *plan["om"]))


def run(dr, i, fields):
    ps = [{**J.BASE, **{k: float(v[j]) for k, v in dr.items()}} for j in range(len(dr["chocp"]))]
    return J.batch([{"p": p, "sc": {"index": i}} for p in ps], fields)


def summarize(o, dr, with_paths=False):
    cols = {k: np.array([x[k] for x in o], dtype=float) for k in MCF}
    mc = dict(stats={k: dict(p5=float(np.percentile(v, 5)), p10=float(np.percentile(v, 10)), p50=float(np.percentile(v, 50)),
                             p90=float(np.percentile(v, 90)), p95=float(np.percentile(v, 95)), moy=float(v.mean()), sd=float(v.std()))
                      for k, v in cols.items()},
              p_van_neg=float(np.mean(cols["van"] < 0)), p_vanAct_neg=float(np.mean(cols["vanAct"] < 0)),
              p_triAct_lt_ke=float(np.mean(cols["triAct"] < K["KE"])), p_dscr_lt_1=float(np.mean(cols["dscrMin"] < 1.0)),
              p_dscr_lt_120=float(np.mean(cols["dscrMin"] < 1.20)), p_dscr_lt_130=float(np.mean(cols["dscrMin"] < 1.30)),
              p_lcoe_gt_tarif=float(np.mean(cols["lcoe"] > R["scen"][NAMES[0]]["tarifMoyen"])))
    if with_paths:
        mc["raw"] = {k: v.tolist() for k, v in cols.items()}
    if with_paths == "fan":
        fa = np.array([x["y.fa"] for x in o], dtype=float)
        cum = np.cumsum(fa, axis=1)
        mc["fan"] = {str(q): np.percentile(cum, q, axis=0).tolist() for q in (5, 25, 50, 75, 95)}
        mc["spearman_vanAct"] = {k: float(stats.spearmanr(dr[k], cols["vanAct"])[0]) for k in dr}
        mc["spearman_dscr"] = {k: float(stats.spearmanr(dr[k], cols["dscrMin"])[0]) for k in dr}
    return mc


mcr = dict(seed=SEED, n=NMC, corr=CORR.tolist(), plans=PLANS, version_moteur="02-engine.js (lecture seule)",
           hyp_commun="production : normale tronquée (μ=1, σ=5 %, bornes 0,80 et 1,10) ; taux : normale tronquée (σ=75 pb, bornes −100 et +300 pb) ; copule gaussienne "
                      "(corrélations : tarif–taux 0,2 ; CAPEX–taux 0,3)", res={}, plans_A={})
dr_c = draws(PLANS["central"], CORR)
mcr["tirages_stats"] = {k: dict(moy=float(np.mean(v)), sd=float(np.std(v)), min=float(np.min(v)), max=float(np.max(v))) for k, v in dr_c.items()}
for i, nm in enumerate(NAMES):
    f = MCF + (["y.fa"] if i == 0 else [])
    mcr["res"][nm] = summarize(run(dr_c, i, f), dr_c, with_paths=("fan" if i == 0 else True))
    print(nm, "P(VAN<0)=%.3f  P50 VAN=%.2f M  P(DSCR<1,2)=%.3f" % (mcr["res"][nm]["p_van_neg"], mcr["res"][nm]["stats"]["van"]["p50"] / 1e6,
                                                                 mcr["res"][nm]["p_dscr_lt_120"]))
# variantes du plan, montage A
mcr["plans_A"]["central"] = {k: v for k, v in mcr["res"][NAMES[0]].items() if k not in ("raw", "fan", "spearman_vanAct", "spearman_dscr")}
dr_p = draws(PLANS["prudent"], CORR)
mcr["plans_A"]["prudent"] = summarize(run(dr_p, 0, MCF), dr_p)
dr_n = draws(PLANS["central"], np.eye(5))
mcr["plans_A"]["central_sans_correlation"] = summarize(run(dr_n, 0, MCF), dr_n)
rng = np.random.default_rng(SEED)
dr_a = dict(chocp=rng.uniform(-.08, .08, NMC), choct=rng.uniform(-.15, .15, NMC), chocc=rng.uniform(-.12, .12, NMC),
            choci=rng.uniform(-.01, .01, NMC), chocom=np.zeros(NMC))
mcr["plans_A"]["application"] = summarize(run(dr_a, 0, MCF), dr_a)
for k, v in mcr["plans_A"].items():
    print("plan", k, "P50 VAN=%.2f  P5=%.2f  P(VAN<0)=%.3f  P(DSCR<1,2)=%.3f  P(DSCR<1)=%.3f" % (
        v["stats"]["van"]["p50"] / 1e6, v["stats"]["van"]["p5"] / 1e6, v["p_van_neg"], v["p_dscr_lt_120"], v["p_dscr_lt_1"]))
R["mc"] = mcr
(OUT / "results.json").write_text(json.dumps(R, ensure_ascii=False), encoding="utf-8")
print("mc ecrit dans results.json")

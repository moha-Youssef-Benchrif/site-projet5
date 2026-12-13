"""Re-implementation Python du modele financier de l'application (assets/js/02-engine.js).

But : (1) validation croisee du moteur JS ; (2) exposer les series intermediaires que le moteur
ne renvoie pas (capital restant du, impot, resultat net), necessaires au tableau d'amortissement
et au compte de resultat previsionnel du rapport.

Ecrit a partir de la lecture du moteur ; les constantes et les matrices horaires sont lues dans
le moteur lui-meme (jsengine.constants) : seule la logique de calcul est re-ecrite ici.
Ce module ne modifie rien dans l'application.
"""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import brentq


def load(constants):
    """Lie le module aux constantes et matrices du moteur JS."""
    g = globals()
    g["K"] = constants["K"]
    g["PROD"] = np.array(constants["PROD"], dtype=float)
    g["CONS"] = np.array(constants["CONS"], dtype=float)
    g["SCEN"] = constants["SCEN"]


def poste(h, hiver):
    # posteH / posteE du moteur : P = pointe, HP = heures pleines, HC = heures creuses
    if hiver:
        return "P" if 17 <= h <= 21 else ("HP" if 7 <= h <= 16 else "HC")
    return "P" if 18 <= h <= 22 else ("HP" if 7 <= h <= 17 else "HC")


def irr_moteur(f):
    """Meme algorithme que le moteur : dichotomie sur [-0,9 ; 2], renvoie 0 si pas de changement de signe."""
    fn = lambda r: sum(v / (1 + r) ** t for t, v in enumerate(f))
    lo, hi = -0.9, 2.0
    if fn(lo) * fn(hi) > 0:
        return 0.0
    for _ in range(120):
        m = (lo + hi) / 2
        if fn(lo) * fn(m) <= 0:
            hi = m
        else:
            lo = m
    return (lo + hi) / 2


def irr_brent(f):
    """TRI independant (scipy.brentq) ; None si pas de racine dans [-0,9 ; 2]."""
    fn = lambda r: sum(v / (1 + r) ** t for t, v in enumerate(f))
    try:
        return brentq(fn, -0.9, 2.0, xtol=1e-14, maxiter=500)
    except ValueError:
        return None


def engine(p, sc):
    k = K
    N = k["N"]
    prod_an1 = p["kwc"] * p["prodspec"] * p["pr"] * (1 - k["PERTE1"]) * (1 - p["chocp"])
    auto = dict(P=0.0, HP=0.0, HC=0.0)
    exc = dict(P=0.0, HP=0.0, HC=0.0)
    auto_t = 0.0
    for m in range(12):
        hiver = (m < 3) or (m > 8)
        for h in range(24):
            pk = PROD[m][h] * prod_an1
            ck = CONS[m][h] * p["conso"]
            a = min(pk, ck)
            ps = poste(h, hiver)
            auto[ps] += a
            exc[ps] += pk - a
            auto_t += a
    exc_t = max(0.0, prod_an1 - auto_t)
    inject = min(exc_t, prod_an1 * k["PLAFOND"])
    prix_moy = (exc["P"] * k["RACHAT_P"] + (exc["HP"] + exc["HC"]) * k["RACHAT_HP"]) / exc_t if exc_t > 0 else k["RACHAT_HP"]
    tP, tHP, tHC = p["tarif"] * k["RATIO_P"], p["tarif"], p["tarif"] * k["RATIO_HC"]
    kt = 1 - p["choct"]
    val_auto = auto["P"] * tP + auto["HP"] * tHP + auto["HC"] * tHC
    eco_an1 = val_auto * kt
    rev_an1 = inject * prix_moy * kt
    res_an1 = -inject * k["TURD"]
    tarif_moyen = val_auto / auto_t if auto_t > 0 else 0.0

    capex_eq = p["kwc"] * p["capex"] * (1 + p["chocc"])
    capex_ht = capex_eq * (1 + k["ETUDES"])
    tva = capex_ht * k["TVA"]
    dette = capex_ht * sc["quotite"]
    taux = sc["taux"] + p["choci"]
    n2 = max(1, sc["mat"] - sc["diff"])
    annuite = taux * dette / (1 - (1 + taux) ** (-n2)) if dette > 0 else 0.0
    dsra = sc["dsraM"] / 12 * annuite
    frais = dette * sc["frais"]
    besoin = capex_ht + frais + sc["struct"] + dsra
    prime = sc["prime"]
    fp = besoin - dette - prime

    cols = ["prod", "produits", "om", "assur", "rempl", "ebitda", "dot", "cap_deb", "interets", "remb",
            "cap_fin", "int_tva", "rai", "imput", "base_is", "is_paye", "resultat_net", "cfads", "service",
            "dscr", "fcff", "fa", "df", "couts", "dsra_var", "is_unlev", "d_bfr"]
    y = {c: [0.0] * (N + 1) for c in cols}
    y["dscr"][0] = None
    y["df"][0] = 1.0
    y["fcff"][0] = -capex_ht - tva
    y["fa"][0] = -fp + prime          # convention du moteur (voir anomalie A1 du rapport d'audit)
    y["cap_fin"][0] = dette

    cap, stock, creance_prev, dsra_prev = dette, frais + sc["struct"], tva, dsra
    for t in range(1, N + 1):
        deg = (1 - k["DEGR"]) ** (t - 1)
        idx = (1 + k["IDX_TARIF"]) ** (t - 1)
        io = (1 + k["IDX_OM"]) ** (t - 1)
        prod = prod_an1 * deg
        produits = eco_an1 * deg * idx + rev_an1 * deg + res_an1 * deg
        om = -capex_ht * k["OM"] * io * (1 + p["chocom"])
        assur = -capex_ht * k["ASSUR"] * io
        rempl = -capex_eq * k["COUT_REMPL"] * io if t == k["AN_REMPL"] else 0.0
        ebitda = produits + om + assur + rempl
        dot = capex_ht / k["DUREE_AMORT"] if t <= k["DUREE_AMORT"] else 0.0
        cap_deb = cap
        int_ = cap_deb * taux
        remb = min(cap_deb, annuite - int_) if (t > sc["diff"] and t <= sc["mat"]) else 0.0
        cap = max(0.0, cap_deb - remb)
        creance = tva if t <= 1 else 0.0
        int_tva = creance_prev * taux
        rai = ebitda - dot - int_ - int_tva
        imput = min(stock, max(0.0, rai))
        base = max(0.0, rai - imput)
        is_paye = -base * k["IS"]
        stock = stock - imput + max(0.0, -rai)
        cfads = ebitda + is_paye - int_tva
        service = int_ + remb
        dsra_now = dsra if t <= sc["mat"] else 0.0
        d_bfr = -(creance - creance_prev)
        is_unlev = -max(0.0, ebitda - dot) * k["IS"]
        row = dict(prod=prod, produits=produits, om=om, assur=assur, rempl=rempl, ebitda=ebitda, dot=dot,
                   cap_deb=cap_deb, interets=int_, remb=remb, cap_fin=cap, int_tva=int_tva, rai=rai,
                   imput=imput, base_is=base, is_paye=is_paye, resultat_net=rai + is_paye, cfads=cfads,
                   service=service, dscr=(cfads / service if service > 1 else None),
                   fcff=ebitda + is_unlev + d_bfr, fa=cfads - service - (dsra_now - dsra_prev),
                   df=1 / (1 + k["R"]) ** t, couts=-(om + assur + rempl), dsra_var=dsra_now - dsra_prev,
                   is_unlev=is_unlev, d_bfr=d_bfr)
        for c, v in row.items():
            y[c][t] = v
        creance_prev, dsra_prev = creance, dsra_now

    R, KE = k["R"], k["KE"]
    van = sum(v / (1 + R) ** t for t, v in enumerate(y["fcff"]))
    van_act = sum(v / (1 + KE) ** t for t, v in enumerate(y["fa"]))
    dscrs = [v for v in y["dscr"] if v is not None]
    dscr_min = min(dscrs) if dscrs else 0.0
    sans = [v for t, v in enumerate(y["dscr"]) if v is not None and t != k["AN_REMPL"]]
    lcoe_num = capex_ht + sum(y["couts"][t] * y["df"][t] for t in range(1, N + 1))
    lcoe_den = sum(y["prod"][t] * y["df"][t] for t in range(1, N + 1))
    cum, pay = 0.0, 0
    for t in range(N + 1):
        cum += y["fcff"][t] * y["df"][t]
        if cum < 0:
            pay = t + 1
    bouclier = sum(y["interets"][t] * y["df"][t] for t in range(1, N + 1)) * k["IS"]
    encours, bonif = dette, 0.0
    for t in range(1, N + 1):
        if t <= sc["mat"]:
            bonif += encours * (k["TAUX_MARCHE"] - taux) * (1 - k["IS"]) * y["df"][t]
            i2 = encours * taux
            r2 = min(encours, annuite - i2) if t > sc["diff"] else 0.0
            encours = max(0.0, encours - r2)
    return dict(prodAn1=prod_an1, autoT=auto_t, excT=exc_t, inject=inject, tauxAuto=auto_t / prod_an1 if prod_an1 > 0 else 0,
                couverture=auto_t / p["conso"] if p["conso"] > 0 else 0, ecoAn1=eco_an1, tarifMoyen=tarif_moyen,
                capexHT=capex_ht, capexEq=capex_eq, tva=tva, dette=dette, fp=fp, besoin=besoin, frais=frais, dsra=dsra,
                taux=taux, annuite=annuite, van=van, vanAct=van_act, tri=irr_moteur(y["fcff"]),
                triAct=irr_moteur(y["fa"]), dscrMin=dscr_min, dscrSansRempl=min(sans) if sans else 0.0,
                lcoe=lcoe_num / lcoe_den if lcoe_den > 0 else 0.0, payback=pay,
                apv=dict(base=van, bouclier=bouclier, bonif=bonif, prime=prime, frais=-(frais + sc["struct"]),
                         total=van + bouclier + bonif + prime - (frais + sc["struct"])),
                auto=auto, exc=exc, y=y)

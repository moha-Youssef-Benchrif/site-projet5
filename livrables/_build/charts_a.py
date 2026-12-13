"""Graphiques energie, ESG et finance (lot A). Lecture de out/results.json, ecriture PNG + SVG + registre."""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from viz_common import *

A, B, C = (R["scen"][n] for n in NAMES)
K = R["K"]
SC = R["scen"]
yrs = np.arange(26)
MOIS = R["energie"]["mois"]
SRC_APP = "Moteur de l’application (assets/js/02-engine.js), cas de base"
SRC_APP_PY = "Moteur de l’application ; séries intermédiaires : ré-implémentation Python validée (écart < 1e-8)"


def Y(nm, k):
    return np.array([np.nan if v is None else v for v in SC[nm]["y"][k]], dtype=float)


E = R["energie"]
prodA = Y(NAMES[0], "prod")

# ============================================================================ ENERGIE
# E01 production et degradation
fig, ax = plt.subplots(figsize=(9.2, 4.4))
ax.bar(yrs[1:], prodA[1:] / 1e3, color=TURQ, width=0.72, zorder=3, label="Production annuelle (MWh)")
ax.set_xlabel("Année d’exploitation")
ax.set_ylabel("Production (MWh/an)")
ax.set_ylim(0, prodA[1] / 1e3 * 1.18)
ax2 = ax.twinx()
ax2.plot(yrs[1:], prodA[1:] / prodA[1] * 100, color=PETROLE, lw=2.2, label="Indice de production (année 1 = 100)")
ax2.set_ylim(80, 102)
ax2.set_ylabel("Indice (année 1 = 100)")
ax2.grid(False)
ax2.spines["right"].set_visible(True)
ax.set_title("La production décroît de 0,5 % par an sur 25 ans")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
save(fig, "E01", "Energy_Charts", "E01_production_degradation", "Courbe de production annuelle et dégradation",
     f"La production passe de {fr(prodA[1] / 1e3, 0)} MWh (année 1) à {fr(prodA[25] / 1e3, 0)} MWh (année 25), soit {pc(prodA[25] / prodA[1] - 1, 1, True)} : "
     f"dégradation de {pc(K['DEGR'], 1)} par an en composé, après une perte de première année de {pc(K['PERTE1'], 1)}.", SRC_APP)

# E02 heatmaps production / consommation / autoconsommation
fig, axs = plt.subplots(1, 3, figsize=(13.2, 4.3), constrained_layout=True)
cm1 = LinearSegmentedColormap.from_list("sol", [BLANC, SOLEIL, "#B45309"])
cm2 = LinearSegmentedColormap.from_list("cons", [BLANC, TURQ, PETROLE])
cm3 = LinearSegmentedColormap.from_list("auto", [BLANC, VERT, "#065F46"])
for ax, key, cm, t in zip(axs, ["heat_prod", "heat_cons", "heat_auto"], [cm1, cm2, cm3],
                          ["Production solaire", "Consommation de l’usine", "Énergie autoconsommée"]):
    M = np.array(E[key]) / 1e3
    im = ax.imshow(M, aspect="auto", cmap=cm, origin="upper")
    ax.set_title(t, fontsize=11.5)
    ax.set_xticks(range(0, 24, 3))
    ax.set_xticklabels([f"{h} h" for h in range(0, 24, 3)])
    ax.set_yticks(range(12))
    ax.set_yticklabels(MOIS)
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cb.set_label("MWh cumulés sur le mois, à l’heure indiquée", fontsize=8)
save(fig, "E02", "Energy_Charts", "E02_heatmap_energie_12x24", "Heatmaps 12 × 24 : production, consommation et autoconsommation",
     "La production se concentre en milieu de journée, sur une plage plus large en été ; la consommation de l’usine suit un profil 2×8 avec une consommation réduite en août. "
     f"L’énergie autoconsommée est le minimum, case par case, des deux profils : {pc(E['autoT'] / E['prod_an1'], 1)} de la production.",
     "Modèle horaire 12 × 24 de l’application (matrices PROD et CONS), cas de base")

# E03 production / consommation mensuelles
fig, ax = plt.subplots(figsize=(9.6, 4.5))
x = np.arange(12)
auto, exc, cons = np.array(E["auto_m"]) / 1e3, np.array(E["exc_m"]) / 1e3, np.array(E["cons_m"]) / 1e3
ax.bar(x, auto, color=VERT, width=0.7, label="Production autoconsommée", zorder=3)
ax.bar(x, exc, bottom=auto, color=SOLEIL, width=0.7, label="Production excédentaire", zorder=3)
ax.plot(x, cons, color=PETROLE, marker="o", lw=2.2, label="Consommation de l’usine", zorder=4)
ax.set_xticks(x)
ax.set_xticklabels(MOIS)
ax.set_ylabel("Énergie (MWh/mois)")
ax.set_title("Production et consommation mensuelles : la baisse d’août crée l’excédent")
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.1))
save(fig, "E03", "Energy_Charts", "E03_production_consommation_mensuelle", "Production et consommation mensuelles",
     f"L’excédent annuel est de {fr(E['excT'] / 1e3, 0)} MWh ({pc(E['excT'] / E['prod_an1'], 1)} de la production) ; {fr(max(exc) , 0)} MWh sont concentrés en {MOIS[int(np.argmax(exc))]} (consommation réduite). "
     f"Le plafond d’injection de {pc(K['PLAFOND'], 0)} de la production n’est donc pas contraignant.", SRC_APP)

# E04 modele vs PVGIS
fig, ax = plt.subplots(figsize=(9.6, 4.4))
pvm = np.array(R["pvgis"]["E_m"])
mod = np.array(E["model_kwh_kwc_m"])
w = 0.38
ax.bar(x - w / 2, mod, w, color=PETROLE, label=f"Modèle de l’application ({fr(mod.sum(), 0)} kWh/kWc/an)", zorder=3)
ax.bar(x + w / 2, pvm, w, color=SOLEIL, label=f"PVGIS-SARAH3, Tanger, 30° plein sud ({fr(R['pvgis']['E_y'], 0)} kWh/kWc/an)", zorder=3)
ax.set_xticks(x)
ax.set_xticklabels(MOIS)
ax.set_ylabel("Production (kWh/kWc/mois)")
ax.set_title("Le modèle est prudent de 5 % par rapport à PVGIS")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=1)
save(fig, "E04", "Energy_Charts", "E04_modele_vs_pvgis", "Productible mensuel : modèle contre PVGIS",
     f"Productible net de première année du modèle : {fr(mod.sum(), 0)} kWh/kWc ; PVGIS donne {fr(R['pvgis']['E_y'], 0)} kWh/kWc/an pour Tanger "
     f"(écart {pc(mod.sum() / R['pvgis']['E_y'] - 1, 1, True)}). La variabilité interannuelle PVGIS est de {fr(R['pvgis']['SD_y'], 0)} kWh/kWc ({pc(R['pvgis']['SD_y'] / R['pvgis']['E_y'], 1)}). "
     "Comparaison indicative : les orientations et pertes ne sont pas identiques.",
     "PVGIS 5.3 (Commission européenne, JRC), base SARAH3, 35,76° N / 5,83° O, pertes système 14 %, consulté le 13/12/2026 ; moteur de l’application")

# E05 Sankey energie
fig, ax = plt.subplots(figsize=(11.5, 4.8))
pa, pe = E["poste_auto"], E["poste_exc"]
nodes = [("prod", 0, "Production\nannée 1"), ("auto", 1, "Autoconsommée"), ("exc", 1, "Excédentaire"),
         ("aP", 2, "Auto – pointe"), ("aHP", 2, "Auto – heures pleines"), ("aHC", 2, "Auto – heures creuses"),
         ("inj", 2, "Injectée au réseau")] + ([("perdu", 2, "Écrêtée (non valorisée)")] if E["perdu"] > 0.5 else [])
v = lambda k: k / 1e3
links = [("prod", "auto", v(E["autoT"]), VERT), ("prod", "exc", v(E["excT"]), SOLEIL),
         ("auto", "aP", v(pa["P"]), VERT), ("auto", "aHP", v(pa["HP"]), VERT), ("auto", "aHC", v(pa["HC"]), VERT),
         ("exc", "inj", v(E["inject"]), SOLEIL)] + ([("exc", "perdu", v(E["perdu"]), ROUGE)] if E["perdu"] > 0.5 else [])
sankey(ax, nodes, links, unit="MWh", fmt=lambda t: fr(t, 0), label_gap=0.10)
ax.set_title("Flux d’énergie de la première année (MWh)", loc="left")
save(fig, "E05", "Energy_Charts", "E05_sankey_energie", "Diagramme de Sankey des flux d’énergie",
     f"Sur {fr(E['prod_an1'] / 1e3, 0)} MWh produits, {fr(E['autoT'] / 1e3, 0)} MWh sont autoconsommés (presque tout aux heures pleines) et {fr(E['inject'] / 1e3, 0)} MWh sont injectés. "
     f"Aucune énergie n’est écrêtée : l’excédent ({fr(E['excT'] / 1e3, 0)} MWh) reste sous le plafond d’injection de {pc(K['PLAFOND'], 0)}.", SRC_APP)

# E06 journee type de juin
fig, ax = plt.subplots(figsize=(9.2, 4.3))
h = np.arange(24)
pj = np.array(E["heat_prod"])[5] / 30
cj = np.array(E["heat_cons"])[5] / 30
aj = np.minimum(pj, cj)
ax.fill_between(h, aj, color=VERT, alpha=0.35, label="Autoconsommation", zorder=2)
ax.plot(h, pj, color=SOLEIL, lw=2.6, label="Production solaire", zorder=3)
ax.plot(h, cj, color=PETROLE, lw=2.6, label="Consommation de l’usine", zorder=3)
ax.set_xlabel("Heure de la journée")
ax.set_ylabel("Énergie (kWh par heure, jour moyen de juin)")
ax.set_xticks(range(0, 24, 3))
ax.set_title("Journée type de juin : production et consommation se superposent")
ax.legend(loc="upper left")
save(fig, "E06", "Energy_Charts", "E06_journee_type_juin", "Journée type de juin",
     f"En juin la production ne dépasse la consommation qu’à {' et '.join(str(i) + ' h' for i in range(24) if pj[i] > cj[i])} (d’au plus {fr(max(pj - cj), 0)} kWh par heure) : l’usine absorbe presque toute l’énergie solaire.", SRC_APP)

# E08 dashboard ESG
es = R["esg"]
fig, axs = plt.subplots(2, 2, figsize=(12, 7))
ax = axs[0, 0]
av_c = np.array([A["autoT"] + A["inject"]]) * 0 + (np.array([(A["autoT"] + A["inject"]) * (1 - K["DEGR"]) ** (t - 1) for t in range(1, 26)]) * es["EF"]["central"] / 1000)
av_h = av_c * es["EF"]["haut"] / es["EF"]["central"]
ax.bar(range(1, 26), av_c, color=VERT, zorder=3, label=f"Facteur central ({fr(es['EF']['central'] * 1000, 0)} gCO₂/kWh)")
ax.plot(range(1, 26), av_h, color=PETROLE, lw=2, label=f"Facteur haut ({fr(es['EF']['haut'] * 1000, 0)} gCO₂/kWh)")
ax.set_ylim(0, av_h.max() * 1.45)
ax.set_title("Émissions évitées par an")
ax.set_ylabel("tCO₂ évitées / an")
ax.set_xlabel("Année")
ax.legend(fontsize=8.5, loc="upper right")
ax = axs[0, 1]
ax.plot(range(1, 26), es["central"]["cumul"], color=VERT, lw=2.6, label="Évitées, facteur central")
ax.plot(range(1, 26), np.cumsum(av_h), color=PETROLE, lw=2.2, label="Évitées, facteur haut")
ax.axhline(es["central"]["lifecycle_t"], color=ROUGE, ls="--", lw=1.8, label=f"Empreinte cycle de vie (borne haute) : {fr(es['central']['lifecycle_t'], 0)} t")
ax.set_title("Cumul sur 25 ans")
ax.set_ylabel("tCO₂")
ax.set_xlabel("Année")
ax.legend(fontsize=8.5)
ax = axs[1, 0]
lab = ["Réseau marocain\n(central)", "Réseau marocain\n(haut)", "PV cycle de vie\n(borne haute)", "PV cycle de vie\n(borne basse)"]
val = [es["EF"]["central"] * 1000, es["EF"]["haut"] * 1000, es["PV_LC"]["haut"] * 1000, es["PV_LC"]["bas"] * 1000]
ax.barh(lab, val, color=[PETROLE, PETROLE, VERT, VERT], zorder=3)
for i, vv in enumerate(val):
    ax.text(vv + 8, i, fr(vv, 0), va="center", fontsize=9.5, fontweight="bold")
ax.invert_yaxis()
ax.set_xlabel("gCO₂e par kWh")
ax.set_title("Facteurs d’émission retenus")
ax = axs[1, 1]
ax.axis("off")
ax.grid(False)
kp = [("Émissions évitées sur 25 ans", f"{fr(es['central']['avoided_total_t'], 0)} tCO₂", VERT),
      ("Bilan net après empreinte cycle de vie", f"{fr(es['central']['net_t'], 0)} tCO₂", PETROLE),
      ("Temps de retour carbone", f"{fr(es['central']['payback_carbone_ans'], 1)} an", SOLEIL)]
for i, (t, val_, c) in enumerate(kp):
    yy = 0.78 - i * 0.30
    ax.add_patch(FancyBboxPatch((0.02, yy - 0.10), 0.96, 0.22, boxstyle="round,pad=0.01,rounding_size=0.03", fc=GRIS, ec=c, lw=2, transform=ax.transAxes))
    ax.text(0.06, yy + 0.04, val_, fontsize=20, fontweight="bold", color=NUIT, transform=ax.transAxes, va="center")
    ax.text(0.06, yy - 0.05, t, fontsize=10, color=ENC, transform=ax.transAxes, va="center")
fig.suptitle("Tableau de bord ESG : contribution climatique du projet (montage A)", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.tight_layout(rect=(0, 0.02, 1, 0.95))
save(fig, "E08", "Energy_Charts", "E08_dashboard_esg", "Tableau de bord ESG",
     f"Sur 25 ans, le projet évite environ {fr(es['central']['avoided_total_t'], 0)} tCO₂ (facteur central, énergie autoconsommée et injectée avec dégradation), "
     f"{fr(es['central']['net_t'], 0)} t après déduction de l’empreinte de cycle de vie (borne haute). Facteur du réseau : statut À confirmer, sources secondaires ; "
     "il décroîtra avec la part des renouvelables, ce qui réduira les émissions évitées futures.",
     "Facteurs : LowCarbonPower (Maroc, avril 2025–mars 2026), Climate Analytics (2019) ; cycle de vie : NREL 2024 (10–36 gCO₂e/kWh, PV au sol, États-Unis) ; énergie : moteur")

# ============================================================================ FINANCE
cbsA, cbsB, cbsC = (R["cbs"][n] for n in NAMES)

# F01 CBS treemap
fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
colors = [PETROLE, TURQ, SOLEIL, VERT, "#64748B", ROUGE]
for ax, nm, cb in zip(axs, NAMES, [cbsA, cbsB, cbsC]):
    items = [("CAPEX clé en main", cb["capex_cle_en_main"] / 1e6), ("TVA préfinancée", cb["tva_prefinancee"] / 1e6), ("Études (5 %)", cb["etudes"] / 1e6),
             ("Frais de dossier", cb["frais_dossier"] / 1e6), ("Structuration", cb["structuration"] / 1e6), ("DSRA", cb["dsra"] / 1e6)]
    small = treemap(ax, items, colors, fmt=lambda v: fr(v, 2) + " M", label_min=0.04, fs=9)
    ax.set_title(nm, fontsize=11.5)
    ax.text(0.5, -0.04, f"Total à t = 0 : {fr(sum(v for _, v in items), 2)} M DH" + ("\n" + " · ".join(f"{l} {fr(v, 2)} M" for l, v, _ in small) if small else ""),
            ha="center", va="top", fontsize=8.8, color=ENC, transform=ax.transAxes)
fig.suptitle("Structure des coûts (CBS) construite à partir des postes du modèle", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.95))
save(fig, "F01", "Financial_Charts", "F01_cbs_treemap", "Cost Breakdown Structure (Treemap)",
     "Le modèle ne détaille pas le CAPEX par équipement : il retient un prix clé en main de 8 000 DH/kWc, majoré de 5 % d’études, plus la TVA préfinancée (récupérée en année 2). "
     "Les montages B et C ajoutent des frais de dossier, une structuration et un compte DSRA. La ventilation par équipement exige des devis EPC.", SRC_APP)

# F02 cascade du besoin de financement (montage B, le plus charge) et A
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.6), sharey=True)
for ax, nm, cb in zip(axs, [NAMES[0], NAMES[1]], [cbsA, cbsB]):
    lab = ["CAPEX\nclé en main", "Études", "Frais de\ndossier", "Structuration", "DSRA", "Besoin de\nfinancement"]
    vals = [cb["capex_cle_en_main"], cb["etudes"], cb["frais_dossier"], cb["structuration"], cb["dsra"], cb["besoin"]]
    waterfall(ax, lab, [v / 1e6 for v in vals], total_idx=(5,), ylabel="M DH", pos=TURQ, tot=PETROLE)
    ax.set_title(nm)
fig.suptitle("Du CAPEX au besoin de financement (hors TVA préfinancée)", x=0.01, ha="left", fontsize=14, fontweight="bold")
save(fig, "F02", "Financial_Charts", "F02_cascade_besoin", "Cascade du besoin de financement",
     f"Le besoin est de {mdh(cbsA['besoin'])} M DH pour le montage A et de {mdh(cbsB['besoin'])} M DH pour le montage B, dont "
     f"{mdh(cbsB['structuration'] + cbsB['frais_dossier'] + cbsB['dsra'])} M DH de frais, de structuration et de réserve : le surcoût de la société de projet.", SRC_APP)

# F03 Sankey financement
fig, axs = plt.subplots(1, 3, figsize=(16, 5.4))
for ax, nm, cb in zip(axs, NAMES, [cbsA, cbsB, cbsC]):
    nodes = [("d", 0, "Dette"), ("fp", 0, "Fonds propres"), ("b", 1, "Besoin"), ("c", 2, "CAPEX clé en main"), ("e", 2, "Études")]
    links = [("d", "b", cb["dette"] / 1e6, TURQ), ("fp", "b", cb["fonds_propres"] / 1e6, SOLEIL),
             ("b", "c", cb["capex_cle_en_main"] / 1e6, PETROLE), ("b", "e", cb["etudes"] / 1e6, VERT)]
    rest = (cb["frais_dossier"] + cb["structuration"] + cb["dsra"]) / 1e6
    if rest > 0:
        nodes.append(("f", 2, "Frais, structuration, DSRA"))
        links.append(("b", "f", rest, ROUGE))
    sankey(ax, nodes, links, unit="M", fmt=lambda t: fr(t, 2), label_size=8.2, label_gap=0.13)
    ax.set_title(nm, fontsize=11.5)
fig.suptitle("Flux de financement : sources et emplois (M DH)", x=0.01, ha="left", fontsize=14, fontweight="bold")
save(fig, "F03", "Financial_Charts", "F03_sankey_financement", "Diagramme de Sankey des flux de financement",
     f"La dette finance {pc(SC[NAMES[0]]['dette'] / SC[NAMES[0]]['besoin'], 0)} du besoin dans le montage A, {pc(B['dette'] / B['besoin'], 0)} dans le B et {pc(C['dette'] / C['besoin'], 0)} dans le C. "
     f"La TVA ({mdh(A['tva'])} M DH) est préfinancée hors plan de financement et récupérée en année 2.", SRC_APP)

# F04 Sankey allocation d'une annee type (an 5, montage A)
t = 5
yA = lambda k: Y(NAMES[0], k)[t]
produits, om, assur, ebitda = yA("produits"), -yA("om"), -yA("assur"), yA("ebitda")
is_p, cfads, interets, remb, fcfe = -yA("is_paye"), yA("cfads"), yA("interets"), yA("remb"), yA("fa")
fig, ax = plt.subplots(figsize=(12, 4.8))
nodes = [("p", 0, "Produits\n(économies + ventes)"), ("o", 1, "O&M"), ("s", 1, "Assurance"), ("e", 1, "EBITDA"),
         ("i", 2, "Impôt (IS)"), ("c", 2, "CFADS"), ("in", 3, "Intérêts"), ("r", 3, "Remboursement\ndu capital"), ("f", 3, "Flux disponible\npour l’actionnaire")]
links = [("p", "o", om / 1e6, "#64748B"), ("p", "s", assur / 1e6, "#94A3B8"), ("p", "e", ebitda / 1e6, TURQ),
         ("e", "i", is_p / 1e6, ROUGE), ("e", "c", cfads / 1e6, VERT), ("c", "in", interets / 1e6, SOLEIL),
         ("c", "r", remb / 1e6, PETROLE), ("c", "f", fcfe / 1e6, VERT)]
sankey(ax, nodes, links, unit="M DH", fmt=lambda v: fr(v, 2), label_size=9)
ax.set_title("Affectation des produits d’une année type (année 5, montage A)", loc="left")
save(fig, "F04", "Financial_Charts", "F04_sankey_cash_annee_type", "Sankey de l’affectation du flux d’une année type",
     f"Sur {mdh(produits)} M DH de produits, {mdh(cfads)} M DH deviennent des CFADS ; le service de la dette absorbe {mdh(interets + remb)} M DH "
     f"({pc((interets + remb) / cfads, 0)} des CFADS) et il reste {mdh(fcfe)} M DH pour l’actionnaire.", SRC_APP_PY)

# F05 flux de tresorerie et cumul
fig, axs = plt.subplots(2, 1, figsize=(10.5, 7.4), sharex=True)
fcff, fa, df = Y(NAMES[0], "fcff"), Y(NAMES[0], "fa"), Y(NAMES[0], "df")
ax = axs[0]
ax.bar(yrs, fcff / 1e6, color=[ROUGE if v < 0 else TURQ for v in fcff], zorder=3, width=0.72, label="FCFF (flux du projet, avant financement)")
ax.plot(yrs, np.cumsum(fcff * df) / 1e6, color=PETROLE, lw=2.4, label="FCFF cumulé actualisé à 7 %")
ax.axhline(0, color=NUIT, lw=0.8)
ax.set_ylabel("M DH")
ax.set_title("Flux du projet (avant financement)")
ax.legend(loc="lower right")
ax = axs[1]
ax.bar(yrs, fa / 1e6, color=[ROUGE if v < 0 else VERT for v in fa], zorder=3, width=0.72, label="FCFE (flux de l’actionnaire, après service de la dette)")
ax.plot(yrs, np.cumsum(fa) / 1e6, color=PETROLE, lw=2.4, label="FCFE cumulé (non actualisé)")
ax.axhline(0, color=NUIT, lw=0.8)
ax.set_ylabel("M DH")
ax.set_xlabel("Année (0 = investissement)")
ax.set_title("Flux de l’actionnaire (après financement)")
ax.legend(loc="upper left")
fig.tight_layout()
save(fig, "F05", "Financial_Charts", "F05_cashflows", "Flux de trésorerie du projet et de l’actionnaire (montage A)",
     f"Le projet débourse {mdh(-fcff[0])} M DH à t = 0 (CAPEX et TVA) ; l’actionnaire n’apporte que {mdh(-fa[0])} M DH grâce à la dette. "
     f"Le creux de l’année 13 est le remplacement des onduleurs. TRI projet {pc(A['tri'], 1)} ; TRI actionnaire {pc(A['triAct'], 1)}.", SRC_APP)

# F06 tresorerie cumulee des trois montages
fig, ax = plt.subplots(figsize=(10, 4.7))
for nm in NAMES:
    cum = np.cumsum(Y(nm, "fa")) / 1e6
    ax.plot(yrs, cum, color=SCOL[nm], lw=2.6, label=f"{nm} ({fr(cum[-1], 1)} M DH à l’année 25)")
ax.axhline(0, color=NUIT, lw=0.8)
ax.set_xlabel("Année")
ax.set_ylabel("Trésorerie cumulée de l’actionnaire (M DH)")
ax.set_title("Trésorerie cumulée de l’actionnaire par montage")
ax.legend(loc="upper left")
save(fig, "F06", "Financial_Charts", "F06_tresorerie_cumulee", "Courbes de trésorerie cumulée",
     "La trésorerie cumulée de l’actionnaire redevient positive en année " + ", ".join(f"{nm.split(' · ')[0]} {next(t for t in range(26) if np.cumsum(Y(nm, 'fa'))[t] >= 0)}" for nm in NAMES) +
     " : le montage B, qui apporte le moins de fonds propres, récupère le plus vite sa mise ; le C inclut une aide non accordée. Valeur résiduelle non modélisée : le modèle s’arrête à l’année 25.", SRC_APP)

# F07 CFADS / service de la dette (A)
fig, (ax, axd) = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1.2], hspace=0.12))
n = 12
cf, sv = Y(NAMES[0], "cfads"), Y(NAMES[0], "service")
ax.bar(yrs[1:n + 1] - 0.2, cf[1:n + 1] / 1e6, 0.4, color=VERT, label="CFADS", zorder=3)
ax.bar(yrs[1:n + 1] + 0.2, sv[1:n + 1] / 1e6, 0.4, color=PETROLE, label="Service de la dette", zorder=3)
ax.set_ylabel("M DH")
ax.set_ylim(0, cf[1:n + 1].max() / 1e6 * 1.3)
ax.legend(loc="upper left", ncol=2)
ax.set_title("CFADS et service de la dette, montage A (années 1 à 12)")
d = Y(NAMES[0], "dscr")
axd.plot(yrs[2:11], d[2:11], color=SOLEIL, marker="o", lw=2.6)
axd.axhline(1.2, color=ROUGE, ls="--", lw=1.2)
axd.axhline(1.3, color=VERT, ls="--", lw=1.2)
for i in range(2, 11):
    axd.text(i, d[i] + 0.03, fr(d[i], 2), ha="center", fontsize=9, fontweight="bold", color="#92400E")
axd.set_ylim(1.1, 1.5)
axd.set_ylabel("DSCR (x)")
axd.set_xlabel("Année")
axd.text(11.9, 1.205, "plancher 1,20x", color=ROUGE, ha="right", fontsize=8.5)
axd.text(11.9, 1.305, "cible 1,30x", color=VERT, ha="right", fontsize=8.5)
save(fig, "F07", "Financial_Charts", "F07_service_dette_cfads", "Graphique du service de la dette et des CFADS",
     f"Année 1 : différé, seuls les intérêts sont payés (DSCR {fr(d[1], 1)}x). Année 2, premier remboursement complet : le DSCR plonge à {fr(d[2], 2)}x, minimum du montage A. "
     f"Il remonte ensuite à {fr(np.nanmin(d[3:11]), 2)}x–{fr(np.nanmax(d[3:11]), 2)}x (années 3 à 10). L’année 2 supporte aussi les intérêts du crédit de TVA.", SRC_APP_PY)

# F08 DSCR annuel A/B/C avec bandes
fig, ax = plt.subplots(figsize=(10.4, 4.9))
band_cols = {"bad": ROUGE, "warn": SOLEIL, "ok": VERT}
bandes = R["DSCR_BANDS"]
top = 2.6
for b in bandes:
    lo, hi = b.get("min", 0.0), b.get("max", top)
    ax.axhspan(lo, hi, color=band_cols[b["cls"]], alpha=0.10, zorder=0)
for thr, lbl in [(1.0, "1,00x"), (1.2, "1,20x"), (1.3, "1,30x"), (1.4, "1,40x")]:
    ax.axhline(thr, color="#94A3B8", lw=0.8, ls="--", zorder=1)
    ax.text(15.45, thr, lbl, fontsize=8.5, va="center", color=ENC)
for nm in NAMES:
    d = Y(nm, "dscr")
    last = SC[nm]["params"]["mat"]
    ax.plot(yrs[1:last + 1], d[1:last + 1], color=SCOL[nm], lw=2.4, marker="o", ms=4.5, label=f"{nm} (min {fr(SC[nm]['dscrMin'], 2)}x)")
ax.set_ylim(0, top)
ax.set_xlim(0.5, 15.9)
ax.set_xlabel("Année")
ax.set_ylabel("DSCR (x)")
ax.set_title("DSCR annuel et bandes de lecture sourcées")
ax.legend(loc="upper right")
save(fig, "F08", "Financial_Charts", "F08_dscr_annuel", "Courbe du DSCR annuel",
     f"Montage A : {fr(A['dscrMin'], 2)}x en année 2 (zone de vigilance, entre le plancher de 1,20x et la cible de 1,30x). Montage B : {fr(B['dscrMin'], 2)}x en année 13 "
     f"(remplacement des onduleurs), {fr(B['dscrSansRempl'], 2)}x hors cette année. Montage C : {fr(C['dscrMin'], 2)}x. "
     "Bandes : sources secondaires (CA-CIB 2020, Morningstar DBRS 2026), statut À vérifier.", SRC_APP_PY)

# F09 capital restant du
fig, ax = plt.subplots(figsize=(9.6, 4.5))
for nm in NAMES:
    ax.step(yrs[:17], Y(nm, "cap_fin")[:17] / 1e6, where="post", color=SCOL[nm], lw=2.6, label=f"{nm} (dette initiale {fr(SC[nm]['dette'] / 1e6, 2)} M DH)")
ax.set_xlabel("Année")
ax.set_ylabel("Capital restant dû (M DH)")
ax.set_title("Amortissement de la dette")
ax.legend()
save(fig, "F09", "Financial_Charts", "F09_capital_restant_du", "Graphique du capital restant dû",
     "L’année 1 est un différé (capital inchangé). Le montage A rembourse en 10 ans, le C en 12 ans, le B en 15 ans : la maturité plus longue du B allège l’annuité mais coûte plus d’intérêts.", SRC_APP_PY)

# F10 VAN en fonction du taux d'actualisation
fig, ax = plt.subplots(figsize=(9.6, 4.8))
rates = np.linspace(0, 0.30, 121)
tt = np.arange(26)
fcffA = Y(NAMES[0], "fcff")
ax.plot(rates * 100, [np.sum(fcffA / (1 + r) ** tt) / 1e6 for r in rates], color=PETROLE, lw=2.8, label="VAN du projet (flux avant financement)")
for nm in NAMES:
    f_ = Y(nm, "fa")
    ax.plot(rates * 100, [np.sum(f_ / (1 + r) ** tt) / 1e6 for r in rates], color=SCOL[nm], lw=1.8, ls="--", label=f"VAN actionnaire {nm}")
ax.axhline(0, color=NUIT, lw=0.8)
ax.axvline(K["R"] * 100, color="#94A3B8", ls=":", lw=1.2)
ax.text(K["R"] * 100 + 0.3, ax.get_ylim()[1] * 0.92, "7 % (taux du projet)", fontsize=8.5, color=ENC)
ax.axvline(K["KE"] * 100, color="#94A3B8", ls=":", lw=1.2)
ax.text(K["KE"] * 100 + 0.3, ax.get_ylim()[1] * 0.78, "Ke 8,79 %", fontsize=8.5, color=ENC)
ax.scatter([A["tri"] * 100], [0], color=PETROLE, zorder=5, s=50)
ax.annotate(f"TRI projet {pc(A['tri'], 1)}", (A["tri"] * 100, 0), (A["tri"] * 100 + 1.2, 6), fontsize=9, arrowprops=dict(arrowstyle="-", color=ENC))
ax.set_xlabel("Taux d’actualisation (%)")
ax.set_ylabel("VAN (M DH)")
ax.set_title("Courbe VAN / taux d’actualisation")
ax.legend(fontsize=8.5)
save(fig, "F10", "Financial_Charts", "F10_van_taux", "Courbe VAN en fonction du taux d’actualisation",
     f"La VAN du projet s’annule au TRI de {pc(A['tri'], 1)}. Les VAN actionnaire croisent zéro entre {pc(min(SC[n]['triAct'] for n in NAMES), 0)} et {pc(max(SC[n]['triAct'] for n in NAMES), 0)} : l’effet de levier relève la rentabilité des fonds propres bien au-dessus du coût des fonds propres de 8,79 %.", SRC_APP)

# F11 comparaison des TRI
fig, ax = plt.subplots(figsize=(9, 4.6))
labs = ["TRI projet\n(identique)"] + [n.split(" · ")[0] + "\nTRI actionnaire" for n in NAMES]
vals = [A["tri"]] + [SC[n]["triAct"] for n in NAMES]
cols = [PETROLE] + [SCOL[n] for n in NAMES]
bars = ax.bar(labs, [v * 100 for v in vals], color=cols, zorder=3, width=0.6)
for b_, v_ in zip(bars, vals):
    ax.text(b_.get_x() + b_.get_width() / 2, v_ * 100 + 0.4, pc(v_, 1), ha="center", fontweight="bold")
ax.axhline(K["KE"] * 100, color=ROUGE, ls="--", lw=1.6)
ax.text(-0.45, K["KE"] * 100 + 0.35, "Ke = 8,79 %", color=ROUGE, ha="left", fontsize=9, fontweight="bold")
ax.axhline(K["R"] * 100, color="#94A3B8", ls=":", lw=1.4)
ax.text(-0.45, K["R"] * 100 - 0.95, "Taux du projet 7 %", color=ENC, ha="left", fontsize=9)
ax.set_ylabel("Taux de rentabilité interne (%)")
ax.set_title("Comparaison des TRI : projet et actionnaire")
save(fig, "F11", "Financial_Charts", "F11_comparaison_tri", "Comparaison des TRI",
     f"Le TRI du projet ({pc(A['tri'], 1)}) dépasse le taux de 7 % : le projet crée de la valeur avant financement. Le levier porte le TRI actionnaire à {pc(A['triAct'], 1)} (A), "
     f"{pc(B['triAct'], 1)} (B) et {pc(C['triAct'], 1)} (C), au-dessus du coût des fonds propres. Le TRI du montage C inclut la bonification du prêt vert, non accordée.", SRC_APP)

# F12 cascades APV
fig, axs = plt.subplots(1, 3, figsize=(14.5, 4.8), sharey=True)
for ax, nm in zip(axs, NAMES):
    a = SC[nm]["js_apv"]
    lab = ["VAN de\nbase", "Bouclier\nfiscal", "Bonifi-\ncation", "Frais et\nstructuration", "APV"]
    vals = [a["base"] / 1e6, a["bouclier"] / 1e6, a["bonif"] / 1e6, a["frais"] / 1e6, a["total"] / 1e6]
    waterfall(ax, lab, vals, total_idx=(0, 4), ylabel="M DH" if ax is axs[0] else "", pos=VERT, neg=ROUGE)
    ax.set_ylim(0, 10)
    ax.set_title(nm)
    if SC[nm]["params"].get("aide"):
        ax.patches[2].set_hatch("///")
        ax.patches[2].set_edgecolor(BLANC)
        ax.text(2, 0.35, "aide non accordée", ha="center", fontsize=8.5, color=BLANC, fontweight="bold", rotation=90)
fig.suptitle("Décomposition de la valeur actuelle nette ajustée (APV)", x=0.01, ha="left", fontsize=14, fontweight="bold")
save(fig, "F12", "Financial_Charts", "F12_waterfall_apv", "Cascade de l’APV par montage",
     f"La VAN de base est identique ({mdh(A['van'])} M DH) : l’actif est le même. Seuls le bouclier fiscal, la bonification et les frais diffèrent. "
     f"APV : A {mdh(A['apv']['total'])}, B {mdh(B['apv']['total'])}, C {mdh(C['apv']['total'])} M DH ; hors aide non accordée, C tombe à {mdh(C['apv_hors_aide'])} M DH et A prend la tête.", SRC_APP)

# F13 seuil de rentabilite : VAN vs tarif
vt = R["van_tarif"]
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(vt["x"], np.array(vt["van"]) / 1e6, color=PETROLE, lw=2.6, label="VAN du projet")
ax.plot(vt["x"], np.array(vt["vanAct"]) / 1e6, color=VERT, lw=2.2, label="VAN actionnaire")
ax.axhline(0, color=NUIT, lw=0.8)
sx = R["seuils"]
for key, lbl, col in [("tarif", "VAN projet = 0", PETROLE), ("tarif_vanAct", "VAN actionnaire = 0", VERT), ("tarif_dscr10", "DSCR = 1,00x", ROUGE), ("tarif_dscr12", "DSCR = 1,20x", SOLEIL)]:
    ax.axvline(sx[key], color=col, ls="--", lw=1.7, label=f"{lbl} : {fr(sx[key], 3)} DH/kWh")
ax.axvline(0.8418, color=NUIT, ls=":", lw=1.6, label="Tarif de base : 0,842 DH/kWh")
ax.set_xlabel("Tarif évité aux heures pleines (DH/kWh HT)")
ax.set_ylabel("VAN (M DH)")
ax.set_title("Seuil de rentabilité en fonction du tarif de l’électricité (montage A)")
ax.legend(loc="upper left", fontsize=9)
save(fig, "F13", "Financial_Charts", "F13_seuil_rentabilite_tarif", "Seuils de rentabilité et de bancabilité selon le tarif",
     f"La VAN du projet s’annule à {fr(sx['tarif'], 4)} DH/kWh (−{fr((1 - sx['tarif'] / 0.8418) * 100, 1)} %). Mais le DSCR de 1,20x est franchi dès {fr(sx['tarif_dscr12'], 3)} DH/kWh, "
     f"soit une baisse de {fr((1 - sx['tarif_dscr12'] / 0.8418) * 100, 1)} % seulement : la bancabilité est plus fragile que la rentabilité.", SRC_APP_PY)

# F14 heatmaps structure
g = R["grille_structure"]
qs, ms = np.array(g["q"]), np.array(g["m"])
fig, axs = plt.subplots(1, 2, figsize=(13.4, 5.2), constrained_layout=True)
tri = np.array(g["triAct"], dtype=float) * 100
ds = np.array([[np.nan if v is None else v for v in row] for row in g["dscrMin"]], dtype=float)
extent = [ms[0] - 0.5, ms[-1] + 0.5, qs[-1] * 100 + 2.5, qs[0] * 100 - 2.5]
im = axs[0].imshow(tri, aspect="auto", cmap=LinearSegmentedColormap.from_list("t", [BLANC, TURQ, PETROLE]), extent=extent)
axs[0].set_title("TRI actionnaire (%)")
fig.colorbar(im, ax=axs[0], shrink=0.85)
im2 = axs[1].imshow(ds, aspect="auto", cmap=LinearSegmentedColormap.from_list("d", [ROUGE, SOLEIL, VERT]), extent=extent, vmin=0.7, vmax=2.2)
axs[1].set_title("DSCR minimum (x), année 13 incluse")
fig.colorbar(im2, ax=axs[1], shrink=0.85)
X, Yq = np.meshgrid(ms, qs * 100)
for lvl, ls in [(1.2, "--"), (1.3, "-")]:
    cs = axs[1].contour(X, Yq, np.nan_to_num(ds, nan=9), levels=[lvl], colors=[NUIT], linewidths=1.8, linestyles=ls)
    axs[1].clabel(cs, fmt={lvl: f"{fr(lvl, 2)}x"}, fontsize=9)
opt = R["optimum_structure"]["1.3"]
for ax in axs:
    ax.scatter([opt["m"]], [opt["q"] * 100], marker="*", s=240, color=SOLEIL, edgecolor=NUIT, zorder=6)
    ax.scatter([10], [70], marker="o", s=90, facecolor="none", edgecolor=NUIT, lw=2, zorder=6)
    ax.set_xlabel("Maturité (ans)")
    ax.set_ylabel("Quotité de dette (%)")
    ax.grid(False)
for ax in axs:
    ax.axvline(12.5, color=NUIT, lw=1.2, ls=":")
axs[1].text(12.7, 12, "falaise : au-delà de 12 ans,\nle service de la dette coïncide\navec l’année 13 (onduleurs)", fontsize=8.3, color=NUIT, va="top")
axs[1].annotate("optimum sous\ncontrainte 1,30x", (opt["m"], opt["q"] * 100), (6.2, 86), fontsize=8.5, fontweight="bold", arrowprops=dict(arrowstyle="-", color=NUIT))
axs[1].annotate("montage A", (10, 70), (5.4, 62), fontsize=8.5, arrowprops=dict(arrowstyle="-", color=NUIT))
save(fig, "F14", "Financial_Charts", "F14_heatmap_dette_maturite", "Heatmap de la structure dette / fonds propres",
     f"Le TRI actionnaire croît avec la quotité, mais le DSCR décroît : c’est l’arbitrage rendement-risque. Sous la contrainte DSCR ≥ 1,30x, l’optimum de VAN actionnaire est "
     f"à {pc(opt['q'], 0)} de dette sur {opt['m']} ans (VAN actionnaire {mdh(opt['vanAct'])} M DH, DSCR {fr(opt['dscrMin'], 2)}x). Le montage A (cercle) est à 70 % sur 10 ans : sous la cible. Au-delà de 12 ans de maturité, le DSCR s’effondre : le service de la dette inclut l’année 13 de remplacement des onduleurs.",
     SRC_APP + " ; grille quotité × maturité (montage A)")

# F15 ciseau tarifaire
fig, ax = plt.subplots(figsize=(9.6, 4.5))
tm = A["tarifMoyen"]
tar = np.array([tm * (1 + K["IDX_TARIF"]) ** (t - 1) for t in range(1, 26)])
ax.plot(range(1, 26), tar, color=PETROLE, lw=2.6, label="Tarif évité moyen, indexé de 2 % par an")
ax.axhline(A["lcoe"], color=VERT, lw=2.6, label=f"LCOE du solaire ({fr(A['lcoe'], 3)} DH/kWh, constant)")
ax.fill_between(range(1, 26), A["lcoe"], tar, color=VERT, alpha=0.15)
ax.set_xlabel("Année")
ax.set_ylabel("DH/kWh (hors taxes)")
ax.set_ylim(0, tar[-1] * 1.1)
ax.set_title("Le ciseau tarifaire : un coût figé contre un tarif indexé")
ax.legend(loc="upper left")
save(fig, "F15", "Financial_Charts", "F15_ciseau_tarifaire", "Évolution du LCOE et du tarif évité",
     f"Le coût actualisé du kWh solaire ({fr(A['lcoe'], 3)} DH) est inférieur au tarif évité ({fr(tm, 3)} DH) dès la première année, et l’écart se creuse avec l’indexation. "
     "Le LCOE est ici une moyenne actualisée à 7 %, sans valeur résiduelle ni impôt.", SRC_APP)

# F16 cascade du resultat (annee 5)
t = 5
vals = [yA("produits"), yA("om"), yA("assur"), yA("ebitda"), -yA("dot"), yA("ebitda") - yA("dot"), -yA("interets"), yA("rai"), yA("is_paye"), yA("resultat_net")]
fig, ax = plt.subplots(figsize=(11.5, 4.7))
lab = ["Produits", "O&M", "Assurance", "EBITDA", "Dotations", "EBIT", "Intérêts", "Résultat\navant impôt", "Impôt", "Résultat net"]
waterfall(ax, lab, [v / 1e6 for v in vals], total_idx=(0, 3, 5, 7, 9), ylabel="M DH", pos=VERT, neg=ROUGE)
ax.set_title("Du produit au résultat net, année 5 (montage A)")
save(fig, "F16", "Financial_Charts", "F16_waterfall_resultat", "Cascade du résultat financier (année 5)",
     f"EBITDA {mdh(yA('ebitda'))} M DH, dotations {mdh(yA('dot'))} M DH, intérêts {mdh(yA('interets'))} M DH : résultat net de {mdh(yA('resultat_net'))} M DH après impôt à {pc(K['IS'], 0)}. "
     "Les dotations sont linéaires sur 20 ans.", SRC_APP_PY)

# F17 dimensionnement
vk = R["van_kwc"]
fig, ax = plt.subplots(figsize=(9.8, 4.7))
ax.plot(vk["x"], np.array(vk["van"]) / 1e6, color=PETROLE, lw=2.7, label="VAN du projet")
ax.plot(vk["x"], np.array(vk["vanAct"]) / 1e6, color=VERT, lw=2.2, label="VAN actionnaire")
iopt = int(np.argmax(vk["van"]))
ax.scatter([vk["x"][iopt]], [vk["van"][iopt] / 1e6], s=120, color=SOLEIL, edgecolor=NUIT, zorder=6)
ax.annotate(f"Optimum {fr(vk['x'][iopt], 0)} kWc\nVAN {mdh(vk['van'][iopt])} M DH", (vk["x"][iopt], vk["van"][iopt] / 1e6), (vk["x"][iopt] + 250, vk["van"][iopt] / 1e6 + 2), arrowprops=dict(arrowstyle="-"), fontsize=9)
ax.scatter([2000], [A["van"] / 1e6], s=90, facecolor="none", edgecolor=NUIT, lw=2, zorder=6)
ax.text(2060, A["van"] / 1e6 - 1.2, "retenu : 2 000 kWc", fontsize=8.5)
ax.axhline(0, color=NUIT, lw=0.8)
ax.set_xlabel("Puissance installée (kWc)")
ax.set_ylabel("VAN (M DH)")
ax2 = ax.twinx()
ax2.plot(vk["x"], np.array(vk["tauxAuto"]) * 100, color=SOLEIL, lw=1.8, ls="--", label="Taux d’autoconsommation (droite)")
ax2.set_ylim(0, 105)
ax2.grid(False)
ax2.spines["right"].set_visible(True)
ax2.set_ylabel("Autoconsommation (%)")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3)
ax.set_title("Quelle puissance installer ? La VAN est une cloche")
save(fig, "F17", "Financial_Charts", "F17_dimensionnement", "Courbe de rentabilité selon la puissance installée",
     f"La VAN du projet est maximale à {fr(vk['x'][iopt], 0)} kWc ({mdh(vk['van'][iopt])} M DH). Le choix de 2 000 kWc abandonne {pc(1 - A['van'] / vk['van'][iopt], 1)} de valeur pour garder une marge de toiture "
     "et de DSCR. Au-delà, l’excédent part au tarif de rachat (0,18–0,21 DH/kWh), quatre à cinq fois inférieur au tarif évité.", SRC_APP)

# F18 front de Pareto
pa_ = R["pareto"]
fig, ax = plt.subplots(figsize=(9.6, 5.2))
sc_ = ax.scatter([p["dscr"] for p in pa_["points"]], [p["triAct"] * 100 for p in pa_["points"]], c=[p["q"] * 100 for p in pa_["points"]], cmap="viridis", s=26, zorder=3)
cb = fig.colorbar(sc_, ax=ax)
cb.set_label("Quotité de dette (%)")
fr_ = pa_["front"]
ax.plot([p["dscr"] for p in fr_], [p["triAct"] * 100 for p in fr_], color=ROUGE, lw=2.4, marker="s", ms=5, label="Front de Pareto (max TRI actionnaire, max DSCR)", zorder=5)
for thr, lb in [(1.2, "plancher 1,20x"), (1.3, "cible 1,30x")]:
    ax.axvline(thr, color=NUIT, ls="--", lw=1.2)
    ax.text(thr + 0.01, ax.get_ylim()[1] * 0.96, lb, fontsize=8.5, rotation=90, va="top")
ax.set_xlim(0.7, 2.5)
ax.set_xlabel("DSCR minimum (x)")
ax.set_ylabel("TRI actionnaire (%)")
ax.set_title("Frontière efficiente : rendement des fonds propres contre couverture de la dette")
ax.legend(loc="upper right")
save(fig, "F18", "Financial_Charts", "F18_front_de_pareto", "Front de Pareto de la structure de financement",
     "Chaque point est une combinaison quotité × maturité du montage A. Le front de Pareto relie les structures qu’aucune autre ne domine : gagner en TRI exige de céder du DSCR. "
     "Analyse complémentaire du rapport, non implémentée dans l’application.", SRC_APP + " ; grille de 304 structures")

# F19 comparaison des structures
fig, axs = plt.subplots(1, 4, figsize=(14.5, 4.4))
cols = [SCOL[n] for n in NAMES]
short = [n.split(" · ")[0] for n in NAMES]
ax = axs[0]
ax.bar(short, [SC[n]["dette"] / 1e6 for n in NAMES], color=TURQ, label="Dette", zorder=3)
ax.bar(short, [SC[n]["fp"] / 1e6 for n in NAMES], bottom=[SC[n]["dette"] / 1e6 for n in NAMES], color=SOLEIL, label="Fonds propres", zorder=3)
ax.set_title("Financement (M DH)", fontsize=11)
ax.legend(fontsize=8.5)
for ax, key, ttl, f_ in [(axs[1], "triAct", "TRI actionnaire (%)", lambda v: v * 100), (axs[2], "dscrMin", "DSCR minimum (x)", lambda v: v),
                         (axs[3], "vanAct", "VAN actionnaire (M DH)", lambda v: v / 1e6)]:
    vals = [f_(SC[n][key]) for n in NAMES]
    bars = ax.bar(short, vals, color=cols, zorder=3)
    for b_, v_ in zip(bars, vals):
        ax.text(b_.get_x() + b_.get_width() / 2, v_ * 1.01, fr(v_, 2 if key == "dscrMin" else 1), ha="center", fontweight="bold", fontsize=9.5)
    ax.set_title(ttl, fontsize=11)
axs[2].axhline(1.30, color=ROUGE, ls="--", lw=1.4)
axs[2].text(-0.4, 1.32, "cible 1,30x", color=ROUGE, ha="left", fontsize=8.5)
fig.suptitle("Comparaison des structures de financement", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.94))
save(fig, "F19", "Financial_Charts", "F19_comparaison_structures", "Comparaison des structures financières",
     f"Le montage C affiche le meilleur TRI actionnaire ({pc(C['triAct'], 1)}) grâce à une aide non accordée ; hors aide, son TRI actionnaire serait de {pc(C['triAct_hors_aide'], 1)}. "
     f"Le montage B a le DSCR minimum le plus bas ({fr(B['dscrMin'], 2)}x) à cause de l’année 13. Seul le montage C dépasse la cible de 1,30x ({fr(C['dscrMin'], 2)}x ; {fr(C['dscrMin_hors_aide'], 2)}x hors aide, car son prêt à maturité de 12 ans allège l’annuité).", SRC_APP)

# F20 decomposition du LCOE
fig, ax = plt.subplots(figsize=(9.4, 4.4))
dfv = Y(NAMES[0], "df")
den = np.sum(prodA[1:] * dfv[1:])
comp = [A["capexHT"] / den, np.sum(-Y(NAMES[0], "om")[1:] * dfv[1:]) / den, np.sum(-Y(NAMES[0], "assur")[1:] * dfv[1:]) / den,
        np.sum(-Y(NAMES[0], "rempl")[1:] * dfv[1:]) / den]
lab = ["CAPEX HT\n(études incluses)", "O&M", "Assurance", "Remplacement\ndes onduleurs", "LCOE"]
waterfall(ax, lab, comp + [sum(comp)], total_idx=(4,), ylabel="DH/kWh", pos=TURQ, fmt=lambda v: fr(v, 3), tot=PETROLE)
ax.set_title("Décomposition du coût actualisé du kWh (LCOE)")
save(fig, "F20", "Financial_Charts", "F20_decomposition_lcoe", "Décomposition du LCOE",
     f"Le LCOE de {fr(A['lcoe'], 3)} DH/kWh se répartit en CAPEX ({fr(comp[0], 3)}), O&M ({fr(comp[1], 3)}), assurance ({fr(comp[2], 3)}) et remplacement des onduleurs ({fr(comp[3], 3)}). "
     f"Le CAPEX pèse {pc(comp[0] / sum(comp), 0)} du coût : c’est la variable à sécuriser par un contrat à prix ferme.", SRC_APP_PY)

dump_registry()
print(len(FIGS), "figures (lot A)")

"""Graphiques de risques et de simulation (lot B). Lit out/results.json (y compris la cle "mc")."""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from viz_common import *
import risques

A, B, C = (R["scen"][n] for n in NAMES)
K = R["K"]
MC = R["mc"]
SRC_APP = "Moteur de l’application (assets/js/02-engine.js)"
SRC_MC = f"Simulation de Monte Carlo du rapport : {MC['n']:,} tirages, graine {MC['seed']}, moteur de l’application".replace(",", " ")
yrs = np.arange(26)

# ============================================================================ R01 matrice des risques 5x5
rows = risques.lignes()
fig, axs = plt.subplots(1, 2, figsize=(13.6, 6.0))


def cellcol(score):
    return {"Critique": "#FCA5A5", "Élevé": "#FDBA74", "Modéré": "#FDE68A", "Faible": "#BBF7D0"}[risques.niveau(score)]


for ax, (pk, ik, ttl) in zip(axs, [("P", "I", "Risque brut (avant mesures)"), ("P_res", "I_res", "Risque résiduel (après mesures)")]):
    for p in range(1, 6):
        for i in range(1, 6):
            ax.add_patch(Rectangle((i - 0.5, p - 0.5), 1, 1, fc=cellcol(p * i), ec=BLANC, lw=2))
    cells = {}
    for r in rows:
        cells.setdefault((r[pk], r[ik]), []).append(r["id"])
    for (p, i), ids in cells.items():
        for j, rid in enumerate(ids):
            col, row = j % 3, j // 3
            ax.text(i - 0.3 + col * 0.3, p + 0.22 - row * 0.28, rid, ha="center", va="center", fontsize=8.6, fontweight="bold", color=NUIT,
                    bbox=dict(boxstyle="round,pad=0.18", fc=BLANC, ec="#64748B", lw=0.7))
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(0.5, 5.5)
    ax.set_xticks(range(1, 6))
    ax.set_yticks(range(1, 6))
    ax.set_xlabel("Impact (1 = négligeable, 5 = majeur)")
    ax.set_ylabel("Probabilité (1 = rare, 5 = quasi certaine)")
    ax.set_title(ttl)
    ax.grid(False)
    ax.spines[:].set_visible(False)
fig.suptitle("Matrice des risques 5 × 5 (évaluation qualitative de l’auteur)", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.tight_layout(rect=(0, 0.02, 1, 0.95))
crit = [r for r in rows if r["niveau"] in ("Critique", "Élevé")]
save(fig, "R01", "Risk_Charts", "R01_matrice_risques_5x5", "Matrice des risques 5 × 5",
     f"{len(rows)} risques identifiés ; {len([r for r in rows if r['niveau'] == 'Critique'])} critique(s) et {len([r for r in rows if r['niveau'] == 'Élevé'])} élevé(s) avant mesures. "
     f"Après mesures : {len([r for r in rows if r['niveau_res'] in ('Critique', 'Élevé')])} risque(s) restent élevés. Les probabilités et impacts sont des jugements à valider par l’équipe ; "
     "les risques F5 (couverture de la dette) et T2 (onduleurs) sont les plus exposés.", "Registre des risques du rapport (annexe) ; notation qualitative de l’auteur")

# ============================================================================ R02 tornade
fig, axs = plt.subplots(1, 2, figsize=(14, 4.9), sharey=False)
LAB = {"choct": "Prix de l’électricité\n(−30 % / +20 %)", "chocp": "Production\n(−20 % / +10 %)", "chocc": "CAPEX\n(−10 % / +25 %)",
       "choci": "Taux d’intérêt\n(−100 pb / +300 pb)", "chocom": "O&M\n(−20 % / +50 %)", "degr": "Dégradation\n(0,3 % / 0,8 % par an)"}
for ax, (k_base, kg, kb, ttl, base) in zip(axs, [("vanAct_base", "vanAct_good", "vanAct_bad", "VAN actionnaire (mesure de l’application)", A["vanAct"]),
                                                   ("van_base", "van_good", "van_bad", "VAN du projet (avant financement)", A["van"])]):
    items = []
    for t in R["tornade"]:
        a, b_ = t[kg], t[kb]
        items.append((t["key"], min(a, b_), max(a, b_)))
    items.sort(key=lambda x: x[2] - x[1])
    for j, (key, lo, hi) in enumerate(items):
        ax.barh(j, (lo - base) / 1e6, left=base / 1e6, color=ROUGE, height=0.62, zorder=3)
        ax.barh(j, (hi - base) / 1e6, left=base / 1e6, color=VERT, height=0.62, zorder=3)
        ax.text(lo / 1e6 - 0.08, j, fr(lo / 1e6 - base / 1e6, 1), ha="right", va="center", fontsize=8.5)
        ax.text(hi / 1e6 + 0.08, j, fr(hi / 1e6 - base / 1e6, 1, True), ha="left", va="center", fontsize=8.5)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([LAB[i[0]] for i in items], fontsize=9)
    ax.axvline(base / 1e6, color=NUIT, lw=1.4)
    ax.set_xlabel("M DH")
    ax.set_title(ttl, fontsize=11.5)
    ax.grid(axis="y", visible=False)
fig.suptitle("Diagramme en tornade : impact de chaque variable sur la valeur", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.tight_layout(rect=(0, 0.02, 1, 0.94))
ta = sorted(R["tornade"], key=lambda t: -abs(t["vanAct_good"] - t["vanAct_bad"]))
save(fig, "R02", "Risk_Charts", "R02_tornade", "Tornado Chart",
     f"Sur la VAN actionnaire, l’amplitude la plus forte vient de « {LAB[ta[0]['key']].splitlines()[0]} » ; la plus faible de « {LAB[ta[-1]['key']].splitlines()[0]} ». "
     "À gauche, la mesure de l’application ; à droite, la VAN du projet, insensible au taux d’intérêt puisque calculée sans dette.", SRC_APP + " ; dégradation : ré-implémentation validée")

# ============================================================================ R03 araignee
fig, ax = plt.subplots(figsize=(9.8, 5.0))
fcol = {"Prix de l’électricité": PETROLE, "Production": VERT, "CAPEX": ROUGE, "Taux d’intérêt": SOLEIL, "O&M": "#64748B"}
for lbl, d in R["araignee"].items():
    ax.plot(np.array(d["f"]) * 100, np.array(d["vanAct"]) / 1e6, lw=2.4, color=fcol[lbl], label=lbl + (" (±3 pts de taux)" if lbl.startswith("Taux") else ""))
ax.axhline(A["vanAct"] / 1e6, color="#94A3B8", lw=0.9)
ax.axhline(0, color=NUIT, lw=0.8)
ax.axvline(0, color="#94A3B8", lw=0.9)
ax.set_xlabel("Variation relative de la variable (%) — prix et production : + = favorable ; CAPEX, taux, O&M : + = défavorable")
ax.set_ylabel("VAN actionnaire (M DH)")
ax.set_title("Diagramme en araignée : sensibilité de la VAN actionnaire")
ax.legend(ncol=2, loc="upper left", fontsize=9)
save(fig, "R03", "Risk_Charts", "R03_araignee", "Graphique de sensibilité en araignée",
     "Les pentes comparent les variables sur une même base de ±30 %. Le prix de l’électricité et la production sont les plus pentues, puis le CAPEX ; "
     "le taux d’intérêt, même à ±3 points, a l’effet le plus faible sur la VAN actionnaire.", SRC_APP)

# ============================================================================ R04 histogramme MC
mA = MC["res"][NAMES[0]]
van = np.array(mA["raw"]["van"]) / 1e6
fig, ax = plt.subplots(figsize=(10, 4.8))
n_, bins, patches = ax.hist(van, bins=70, color=TURQ, edgecolor=BLANC, zorder=3)
for p_, b0 in zip(patches, bins[:-1]):
    if b0 < 0:
        p_.set_facecolor(ROUGE)
st = mA["stats"]["van"]
for q, lbl, c in [(st["p5"], "P5", ROUGE), (st["p50"], "P50", PETROLE), (st["p95"], "P95", VERT)]:
    ax.axvline(q / 1e6, color=c, lw=2, ls="--")
    ax.text(q / 1e6, ax.get_ylim()[1] * 0.97, f"{lbl} : {mdh(q)}", rotation=90, ha="right", va="top", fontsize=9, color=c, fontweight="bold")
ax.axvline(0, color=NUIT, lw=1.4)
ax.axvline(A["van"] / 1e6, color=SOLEIL, lw=2, ls=":")
ax.text(A["van"] / 1e6 + 0.15, ax.get_ylim()[1] * 0.82, f"cas de base\n{mdh(A['van'])} M DH", fontsize=9, color="#92400E", fontweight="bold")
ax.set_xlabel("VAN du projet (M DH)")
ax.set_ylabel(f"Nombre de tirages (sur {MC['n']:,})".replace(",", " "))
ax.set_title("Distribution de la VAN du projet (Monte Carlo)")
save(fig, "R04", "Risk_Charts", "R04_histogramme_monte_carlo", "Histogramme de la simulation de Monte Carlo",
     f"VAN médiane {mdh(st['p50'])} M DH, 90 % des tirages entre {mdh(st['p5'])} et {mdh(st['p95'])} M DH. Probabilité de VAN négative : {pc(mA['p_van_neg'], 1)}. "
     f"La médiane est inférieure au cas de base ({mdh(A['van'])} M DH) car les distributions de coûts et de tarif sont asymétriques (risques plus probables à la baisse).", SRC_MC)

# ============================================================================ R05 CDF
fig, ax = plt.subplots(figsize=(9.6, 4.8))
for nm in NAMES:
    v = np.sort(np.array(MC["res"][nm]["raw"]["vanAct"]) / 1e6)
    ax.plot(v, np.arange(1, len(v) + 1) / len(v) * 100, color=SCOL[nm], lw=2.6, label=nm)
ax.axvline(0, color=NUIT, lw=1.2)
for q in (5, 50, 95):
    ax.axhline(q, color="#CBD5E1", lw=0.8, ls=":")
ax.set_xlabel("VAN actionnaire (M DH)")
ax.set_ylabel("Probabilité cumulée (%)")
ax.set_title("Fonction de répartition de la VAN actionnaire")
ax.legend(loc="lower right")
save(fig, "R05", "Risk_Charts", "R05_cdf_van_actionnaire", "Courbe de distribution cumulative",
     "Chaque courbe donne la probabilité d’obtenir une VAN actionnaire inférieure à une valeur. Les trois montages restent très majoritairement positifs ; le montage C inclut la bonification non accordée.", SRC_MC)

# ============================================================================ R06 box plots
fig, axs = plt.subplots(1, 3, figsize=(14, 4.9))
short = [n.split(" · ")[0] for n in NAMES]
for ax, key, ttl, f_ in [(axs[0], "vanAct", "VAN actionnaire (M DH)", lambda v: np.array(v) / 1e6), (axs[1], "dscrMin", "DSCR minimum (x)", np.array),
                         (axs[2], "triAct", "TRI actionnaire (%)", lambda v: np.array(v) * 100)]:
    data = [f_(MC["res"][n]["raw"][key]) for n in NAMES]
    bp = ax.boxplot(data, tick_labels=short, whis=(5, 95), showfliers=False, patch_artist=True, widths=0.55, medianprops=dict(color=NUIT, lw=2))
    for patch, c in zip(bp["boxes"], [SCOL[n] for n in NAMES]):
        patch.set_facecolor(c)
        patch.set_alpha(0.75)
    ax.set_title(ttl, fontsize=11.5)
axs[1].axhline(1.2, color=ROUGE, ls="--", lw=1.4)
axs[1].axhline(1.3, color=VERT, ls="--", lw=1.4)
axs[1].text(3.45, 1.215, "1,20x", color=ROUGE, ha="right", fontsize=8.5)
axs[1].text(3.45, 1.315, "1,30x", color=VERT, ha="right", fontsize=8.5)
axs[2].axhline(K["KE"] * 100, color=ROUGE, ls="--", lw=1.4)
fig.suptitle("Boîtes à moustaches (Monte Carlo) : boîte = P25–P75, moustaches = P5–P95", x=0.01, ha="left", fontsize=13.5, fontweight="bold")
fig.tight_layout(rect=(0, 0.02, 1, 0.93))
save(fig, "R06", "Risk_Charts", "R06_boxplot_structures", "Box Plot des résultats par montage",
     f"Le DSCR minimum médian vaut {fr(MC['res'][NAMES[0]]['stats']['dscrMin']['p50'], 2)}x (A), {fr(MC['res'][NAMES[1]]['stats']['dscrMin']['p50'], 2)}x (B) et {fr(MC['res'][NAMES[2]]['stats']['dscrMin']['p50'], 2)}x (C). "
     "Le B reste sous 1,20x dans presque tous les tirages (année 13) ; l’intervalle du A chevauche le plancher de 1,20x : la bancabilité est la fragilité du projet.", SRC_MC)

# ============================================================================ R07 fan chart
fig, ax = plt.subplots(figsize=(10, 4.9))
fan = {int(k): np.array(v) / 1e6 for k, v in mA["fan"].items()}
ax.fill_between(yrs, fan[5], fan[95], color=TURQ, alpha=0.20, label="P5 – P95", zorder=2)
ax.fill_between(yrs, fan[25], fan[75], color=TURQ, alpha=0.40, label="P25 – P75", zorder=2)
ax.plot(yrs, fan[50], color=PETROLE, lw=2.8, label="Médiane (P50)", zorder=3)
ax.plot(yrs, np.cumsum(A["y"]["fa"]) / 1e6, color=SOLEIL, lw=2.2, ls="--", label="Cas de base", zorder=3)
ax.axhline(0, color=NUIT, lw=0.9)
ax.set_xlabel("Année")
ax.set_ylabel("Trésorerie cumulée de l’actionnaire (M DH)")
ax.set_title("Fan chart : trésorerie cumulée de l’actionnaire (montage A)")
ax.legend(loc="upper left")
save(fig, "R07", "Risk_Charts", "R07_fan_chart_tresorerie", "Fan chart des projections financières",
     f"À l’année 25, la trésorerie cumulée de l’actionnaire est comprise entre {fr(fan[5][-1], 1)} et {fr(fan[95][-1], 1)} M DH (P5–P95), médiane {fr(fan[50][-1], 1)} M DH. "
     "L’éventail s’ouvre avec le temps parce que les écarts de production, de tarif et de charges se cumulent.", SRC_MC)

# ============================================================================ R08 matrice production x tarif
mt = R["matrice_prod_tarif"]
fig, axs = plt.subplots(1, 2, figsize=(14, 5.4))
V = np.array(mt["vanAct"]) / 1e6
D = np.array(mt["dscr"])
pr, tf = np.array(mt["prod"]) * 100, np.array(mt["tarif"]) * 100
for ax, M, ttl, cm, fmt_, mid in [(axs[0], V, "VAN actionnaire (M DH)", LinearSegmentedColormap.from_list("v", [ROUGE, BLANC, VERT]), lambda v: fr(v, 1), 0.0),
                                  (axs[1], D, "DSCR minimum (x)", LinearSegmentedColormap.from_list("d", [ROUGE, SOLEIL, VERT]), lambda v: fr(v, 2), None)]:
    if mid is not None:
        mx = np.abs(M).max()
        im = ax.imshow(M, cmap=cm, vmin=-mx, vmax=mx, aspect="auto", origin="lower")
    else:
        im = ax.imshow(M, cmap=cm, vmin=0.5, vmax=2.0, aspect="auto", origin="lower")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, fmt_(M[i, j]), ha="center", va="center", fontsize=7.6, color=NUIT)
    ax.set_xticks(range(len(tf)))
    ax.set_xticklabels([f"{t:+.0f} %".replace("-", "−") for t in tf], fontsize=8.5)
    ax.set_yticks(range(len(pr)))
    ax.set_yticklabels([f"{p:+.0f} %".replace("-", "−") for p in pr], fontsize=8.5)
    ax.set_xlabel("Variation du tarif de l’électricité")
    ax.set_ylabel("Variation de la production")
    ax.set_title(ttl, fontsize=11.5)
    ax.grid(False)
    fig.colorbar(im, ax=ax, shrink=0.85)
fig.suptitle("Matrice de sensibilité combinée : production × tarif (montage A)", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.tight_layout(rect=(0, 0.02, 1, 0.94))
save(fig, "R08", "Risk_Charts", "R08_matrice_sensibilite", "Matrice de sensibilité production × tarif",
     f"Les variations sont combinées : avec une production de −10 % et un tarif de −8 %, le DSCR minimum tombe à {fr(D[3, 3], 2)}x (sous 1,20x) alors que la VAN actionnaire reste positive ({mdh(V[3, 3] * 1e6)} M DH). "
     "La rentabilité résiste mieux que la bancabilité.", SRC_APP)

# ============================================================================ R09 surface 3D
sv = R["surface_van"]
fig = plt.figure(figsize=(10, 6.4))
ax = fig.add_subplot(111, projection="3d")
Xg, Yg = np.meshgrid(np.array(sv["capex"]), np.array(sv["kwc"]))
Z = np.array(sv["van"]) / 1e6
surf = ax.plot_surface(Xg, Yg, Z, cmap=LinearSegmentedColormap.from_list("s", [ROUGE, BLANC, VERT]), edgecolor="#CBD5E1", lw=0.3, alpha=0.95,
                       vmin=-np.abs(Z).max(), vmax=np.abs(Z).max())
ax.contour(Xg, Yg, Z, levels=[0], colors=[NUIT], linewidths=2.2, offset=Z.min())
ax.set_xlabel("CAPEX (DH/kWc)", labelpad=8)
ax.set_ylabel("Puissance (kWc)", labelpad=8)
ax.set_zlabel("VAN du projet (M DH)", labelpad=6)
ax.view_init(elev=26, azim=-58)
ax.set_title("Surface de la VAN selon la puissance installée et le CAPEX", loc="left")
fig.colorbar(surf, ax=ax, shrink=0.6, pad=0.08, label="M DH")
save(fig, "R09", "Risk_Charts", "R09_surface_3d_van", "Surface 3D de la VAN",
     "La ligne noire au pied de la surface est la courbe de VAN nulle. À CAPEX élevé, il faut rester près de l’optimum de puissance ; à CAPEX bas, la plage de puissances rentables s’élargit.", SRC_APP)

# ============================================================================ R10 scenarios
cas = R["cas"]
names_cas = ["Pessimiste", "Central", "Optimiste"]
fig, axs = plt.subplots(1, 4, figsize=(15.5, 4.7))
for ax, key, ttl, f_ in [(axs[0], "van", "VAN du projet (M DH)", lambda v: v / 1e6), (axs[1], "triAct", "TRI actionnaire (%)", lambda v: v * 100),
                         (axs[2], "dscrMin", "DSCR minimum (x)", lambda v: v), (axs[3], "lcoe", "LCOE (DH/kWh)", lambda v: v)]:
    w = 0.26
    for j, nm in enumerate(NAMES):
        vals = [f_(cas[c][nm][key]) for c in names_cas]
        bars = ax.bar(np.arange(3) + (j - 1) * w, vals, w, color=SCOL[nm], label=nm.split(" · ")[0] if key == "van" else None, zorder=3)
        for b_, v_ in zip(bars, vals):
            ax.text(b_.get_x() + b_.get_width() / 2, v_ + (0.02 if v_ >= 0 else -0.02) * max(abs(x) for x in vals), fr(v_, 2 if key in ("dscrMin", "lcoe") else 1),
                    ha="center", fontsize=7.4, rotation=90, va="bottom" if v_ >= 0 else "top")
    ax.set_xticks(range(3))
    ax.set_xticklabels(names_cas)
    ax.set_title(ttl, fontsize=11)
    ax.axhline(0, color=NUIT, lw=0.8)
axs[2].axhline(1.2, color=ROUGE, ls="--", lw=1.3)
axs[0].legend(title="Montage", fontsize=8.5, title_fontsize=8.5)
fig.suptitle("Scénarios pessimiste, central et optimiste", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.tight_layout(rect=(0, 0.02, 1, 0.94))
d_ = R["cas_def"]
save(fig, "R10", "Risk_Charts", "R10_scenarios", "Comparaison des scénarios",
     f"Pessimiste : production −{d_['Pessimiste']['chocp'] * 100:.0f} %, tarif −{d_['Pessimiste']['choct'] * 100:.0f} %, CAPEX +{d_['Pessimiste']['chocc'] * 100:.0f} %, taux +{d_['Pessimiste']['choci'] * 1e4:.0f} pb, O&M +{d_['Pessimiste']['chocom'] * 100:.0f} %. "
     f"Optimiste : les amplitudes symétriques (O&M −{abs(d_['Optimiste']['chocom']) * 100:.0f} %). Montage A : VAN projet de {mdh(cas['Pessimiste'][NAMES[0]]['van'])} / {mdh(cas['Central'][NAMES[0]]['van'])} / {mdh(cas['Optimiste'][NAMES[0]]['van'])} M DH ; "
     f"DSCR minimum de {fr(cas['Pessimiste'][NAMES[0]]['dscrMin'], 2)}x / {fr(cas['Central'][NAMES[0]]['dscrMin'], 2)}x / {fr(cas['Optimiste'][NAMES[0]]['dscrMin'], 2)}x.", SRC_APP + " ; amplitudes : bornes de la simulation de l’application")

# ============================================================================ R11 robustesse du plan de tirage + R12 importance
pl = MC["plans_A"]
order = [("central", "Central\n(réf.)"), ("prudent", "Prudent"), ("central_sans_correlation", "Central sans\ncorrélation"), ("application", "Plan de\nl’application")]
fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
x = np.arange(len(order))
for ax, f_, ttl in [(axs[0], lambda m: m["stats"]["van"]["p50"] / 1e6, "VAN projet médiane (M DH)"), (axs[1], lambda m: m["stats"]["van"]["p5"] / 1e6, "VAN projet P5 (M DH)"),
                    (axs[2], lambda m: m["p_dscr_lt_120"] * 100, "Probabilité de DSCR < 1,20x (%)")]:
    vals = [f_(pl[k]) for k, _ in order]
    bars = ax.bar(x, vals, color=[PETROLE, ROUGE, TURQ, SOLEIL], zorder=3, width=0.65)
    for b_, v_ in zip(bars, vals):
        ax.text(b_.get_x() + b_.get_width() / 2, v_ + 0.01 * max(abs(t) for t in vals), fr(v_, 1), ha="center", fontweight="bold", fontsize=9.5)
    ax.set_xticks(x)
    ax.set_xticklabels([l for _, l in order], fontsize=8.5)
    ax.set_title(ttl, fontsize=11)
    ax.axhline(0, color=NUIT, lw=0.8)
fig.suptitle("Robustesse au choix des distributions (montage A, 10 000 tirages chacun)", x=0.01, ha="left", fontsize=13.5, fontweight="bold")
fig.tight_layout(rect=(0, 0.02, 1, 0.93))
save(fig, "R11", "Risk_Charts", "R11_robustesse_monte_carlo", "Robustesse de la simulation aux hypothèses de distribution",
     f"Le choix des distributions déplace la VAN médiane de {mdh(min(pl[k]['stats']['van']['p50'] for k, _ in order))} à {mdh(max(pl[k]['stats']['van']['p50'] for k, _ in order))} M DH, "
     f"mais la conclusion sur le DSCR est stable : la probabilité de passer sous 1,20x va de {pc(min(pl[k]['p_dscr_lt_120'] for k, _ in order), 0)} à {pc(max(pl[k]['p_dscr_lt_120'] for k, _ in order), 0)}. "
     "Les calibrages sont des hypothèses de travail, non étalonnées sur des observations.", SRC_MC)

fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
lab = {"chocp": "Production", "choct": "Tarif", "chocc": "CAPEX", "choci": "Taux d’intérêt", "chocom": "O&M"}
for ax, key, ttl in [(axs[0], "spearman_vanAct", "Corrélation de rang avec la VAN actionnaire"), (axs[1], "spearman_dscr", "Corrélation de rang avec le DSCR minimum")]:
    d = mA[key]
    items = sorted(d.items(), key=lambda kv: abs(kv[1]))
    ax.barh([lab[k] for k, _ in items], [v for _, v in items], color=[PETROLE if v > 0 else ROUGE for _, v in items], zorder=3)
    for j, (_, v) in enumerate(items):
        ax.text(v + (0.02 if v >= 0 else -0.02), j, fr(v, 2), va="center", ha="left" if v >= 0 else "right", fontsize=9)
    ax.axvline(0, color=NUIT, lw=0.8)
    ax.set_xlim(-1.05, 1.05)
    ax.set_title(ttl, fontsize=11)
    ax.set_xlabel("Coefficient de Spearman (choc : + = baisse de production ou de tarif, hausse de coûts)")
fig.tight_layout()
sp = sorted(mA["spearman_vanAct"].items(), key=lambda kv: -abs(kv[1]))
save(fig, "R12", "Risk_Charts", "R12_importance_variables", "Importance des variables dans la simulation",
     f"Dans la simulation, la variable la plus liée à la VAN actionnaire est « {lab[sp[0][0]]} » (ρ = {fr(sp[0][1], 2)}), devant « {lab[sp[1][0]]} » (ρ = {fr(sp[1][1], 2)}). "
     "Le signe est celui du choc : un choc de production ou de tarif positif est une baisse.", SRC_MC)

dump_registry()
print(len(FIGS), "figures (lot B)")

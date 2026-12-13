"""Versions HTML interactives (Plotly, hors ligne) de quelques graphiques cles. Les graphiques du PDF ne sont PAS interactifs."""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from viz_common import R, NAMES, VIZ, fr, mdh, pc

OUT = VIZ / "HTML"
OUT.mkdir(parents=True, exist_ok=True)
PET, SOL, VERT, ROU, TURQ, NUIT = "#0F4C5C", "#FBBF24", "#10B981", "#EF4444", "#06B6D4", "#0B1220"
A, B, C = (R["scen"][n] for n in NAMES)
LAY = dict(font=dict(family="Calibri, Segoe UI, sans-serif", size=13), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", margin=dict(l=60, r=30, t=70, b=60))


def save(fig, name, title):
    fig.update_layout(title=dict(text=title, x=0.01), **LAY)
    fig.write_html(OUT / f"{name}.html", include_plotlyjs="directory", full_html=True, config=dict(displaylogo=False, responsive=True))


# 1. Sankey du financement (montage A) et de l'allocation d'une annee type
cb = R["cbs"][NAMES[0]]
labels = ["Dette", "Fonds propres", "Besoin de financement", "CAPEX clé en main", "Études", "Frais de dossier"]
src = [0, 1, 2, 2, 2]
dst = [2, 2, 3, 4, 5]
val = [cb["dette"], cb["fonds_propres"], cb["capex_cle_en_main"], cb["etudes"], cb["frais_dossier"]]
fig = go.Figure(go.Sankey(node=dict(label=labels, color=[PET, SOL, NUIT, TURQ, VERT, ROU], pad=20, thickness=18),
                          link=dict(source=src, target=dst, value=[v / 1e6 for v in val], color=["rgba(15,76,92,.35)", "rgba(251,191,36,.45)", "rgba(15,76,92,.25)", "rgba(16,185,129,.35)", "rgba(239,68,68,.35)"],
                                    hovertemplate="%{source.label} → %{target.label}<br>%{value:.2f} M DH<extra></extra>")))
save(fig, "sankey_financement_A", "Flux de financement du montage A (M DH)")

# 2. Histogramme de Monte Carlo (VAN du projet) avec percentiles
mA = R["mc"]["res"][NAMES[0]]
van = np.array(mA["raw"]["van"]) / 1e6
fig = go.Figure(go.Histogram(x=van, nbinsx=70, marker_color=TURQ, hovertemplate="VAN %{x:.2f} M DH<br>%{y} tirages<extra></extra>"))
for q, lbl, c in [("p5", "P5", ROU), ("p50", "P50", PET), ("p95", "P95", VERT)]:
    x = mA["stats"]["van"][q] / 1e6
    fig.add_vline(x=x, line=dict(color=c, dash="dash", width=2), annotation_text=f"{lbl} {fr(x, 2)}", annotation_position="top")
fig.add_vline(x=0, line=dict(color=NUIT, width=2))
fig.add_vline(x=A["van"] / 1e6, line=dict(color=SOL, dash="dot", width=2), annotation_text=f"cas de base {fr(A['van'] / 1e6, 2)}", annotation_position="bottom right")
fig.update_xaxes(title="VAN du projet (M DH)")
fig.update_yaxes(title="Nombre de tirages")
save(fig, "monte_carlo_van", f"Simulation de Monte Carlo : {R['mc']['n']:,} tirages, graine {R['mc']['seed']}".replace(",", " "))

# 3. Cartes de chaleur de la structure
g = R["grille_structure"]
tri = np.array(g["triAct"]) * 100
ds = np.array([[np.nan if v is None else v for v in r] for r in g["dscrMin"]], dtype=float)
fig = make_subplots(rows=1, cols=2, subplot_titles=("TRI actionnaire (%)", "DSCR minimum (x), année 13 incluse"), horizontal_spacing=0.12)
fig.add_trace(go.Heatmap(z=tri, x=g["m"], y=[q * 100 for q in g["q"]], colorscale=[[0, "#FFFFFF"], [0.5, TURQ], [1, PET]], colorbar=dict(x=0.44, title="%"),
                         hovertemplate="maturité %{x} ans<br>quotité %{y} %<br>TRI %{z:.1f} %<extra></extra>"), row=1, col=1)
fig.add_trace(go.Heatmap(z=ds, x=g["m"], y=[q * 100 for q in g["q"]], colorscale=[[0, ROU], [0.5, SOL], [1, VERT]], zmin=0.7, zmax=2.2, colorbar=dict(title="x"),
                         hovertemplate="maturité %{x} ans<br>quotité %{y} %<br>DSCR %{z:.2f}x<extra></extra>"), row=1, col=2)
fig.update_xaxes(title="Maturité (ans)")
fig.update_yaxes(title="Quotité de dette (%)", row=1, col=1)
save(fig, "heatmap_structure", "Structure dette / fonds propres : rendement et couverture (montage A)")

# 4. Surface 3D de la VAN
sv = R["surface_van"]
fig = go.Figure(go.Surface(x=sv["capex"], y=sv["kwc"], z=(np.array(sv["van"]) / 1e6), colorscale=[[0, ROU], [0.5, "#FFFFFF"], [1, VERT]], cmid=0,
                           hovertemplate="CAPEX %{x} DH/kWc<br>%{y} kWc<br>VAN %{z:.2f} M DH<extra></extra>"))
fig.update_layout(scene=dict(xaxis_title="CAPEX (DH/kWc)", yaxis_title="Puissance (kWc)", zaxis_title="VAN du projet (M DH)"))
save(fig, "surface_3d_van", "VAN du projet selon la puissance installée et le CAPEX")

# 5. Tornade interactive
rows = sorted(R["tornade"], key=lambda t: abs(t["vanAct_good"] - t["vanAct_bad"]))
LAB = {"choct": "Prix de l’électricité", "chocp": "Production", "chocc": "CAPEX", "choci": "Taux d’intérêt", "chocom": "O&M", "degr": "Dégradation"}
base = A["vanAct"] / 1e6
fig = go.Figure()
for t in rows:
    lo, hi = min(t["vanAct_good"], t["vanAct_bad"]) / 1e6, max(t["vanAct_good"], t["vanAct_bad"]) / 1e6
    fig.add_trace(go.Bar(y=[LAB[t["key"]]], x=[lo - base], base=base, orientation="h", marker_color=ROU, showlegend=False, hovertemplate=f"{LAB[t['key']]}<br>borne défavorable : {fr(lo, 2)} M DH<extra></extra>"))
    fig.add_trace(go.Bar(y=[LAB[t["key"]]], x=[hi - base], base=base, orientation="h", marker_color=VERT, showlegend=False, hovertemplate=f"{LAB[t['key']]}<br>borne favorable : {fr(hi, 2)} M DH<extra></extra>"))
fig.add_vline(x=base, line=dict(color=NUIT, width=2))
fig.update_layout(barmode="overlay")
fig.update_xaxes(title="VAN actionnaire (M DH)")
save(fig, "tornade_van_actionnaire", "Diagramme en tornade : VAN actionnaire du montage A")

# 6. Courbe DSCR annuel interactive des trois montages
fig = go.Figure()
cols = {NAMES[0]: PET, NAMES[1]: SOL, NAMES[2]: VERT}
for nm in NAMES:
    s = R["scen"][nm]
    mat = s["params"]["mat"]
    d = [None if v is None else v for v in s["y"]["dscr"]]
    fig.add_trace(go.Scatter(x=list(range(1, mat + 1)), y=d[1:mat + 1], mode="lines+markers", name=nm, line=dict(color=cols[nm], width=3),
                             hovertemplate="année %{x}<br>DSCR %{y:.2f}x<extra>" + nm + "</extra>"))
for thr, lbl in [(1.0, "1,00x"), (1.2, "plancher 1,20x"), (1.3, "cible 1,30x")]:
    fig.add_hline(y=thr, line=dict(color="#94A3B8", dash="dash"), annotation_text=lbl, annotation_position="right")
fig.update_yaxes(title="DSCR (x)", range=[0, 2.6])
fig.update_xaxes(title="Année")
save(fig, "dscr_annuel", "DSCR annuel des trois montages (production P50, année 13 incluse)")
print("6 fichiers HTML interactifs dans", OUT)

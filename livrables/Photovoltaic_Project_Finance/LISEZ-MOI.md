# Montage financier d'un projet photovoltaïque : dossier de livraison

Produit le 13 décembre 2026 à partir de l'application du dépôt `site-projet5` (branche `refonte-verre`).
**L'application n'a pas été modifiée pendant l'audit** (vérifié par `git status` sur `assets/`, `src/`, `build.py`, `index.html`, `dist/`, `test.mjs`). Deux interventions ont suivi, à la demande de l'auteur : l'anomalie A12 corrigée (textes de la section Soutenance, commit `7a9d904`) et l'anomalie A5 documentée (bêta et prime de risque ajoutés au tableau des hypothèses, commit `4ca26c7`).

## Contenu

| Dossier | Fichiers |
|---|---|
| `01_Rapport/` | `01_Rapport_Montage_Financier_Photovoltaique.docx` et `.pdf` : 88 pages A4, 64 figures, 45 tableaux, 8 équations. Même modèle de contenu pour les deux formats. |
| `02_Presentation/` | `02_Presentation_Montage_Financier_Photovoltaique.pptx` et `.pdf` : 39 diapositives 16:9, notes du présentateur, 5 graphiques natifs modifiables. |
| `03_Visualisations/` | 53 figures en PNG (200 dpi) classées par famille, les mêmes en SVG (`SVG/`), 6 pages interactives Plotly hors ligne (`HTML/`). |
| `04_Application_Screenshots/` | 18 captures authentiques de l'application et `legendes_captures.json` (titre, légende, description, paramètres, résultats affichés). |
| `05_Validation/` | `Rapport_Audit.pdf` (matrice d'audit, anomalies, contrôle qualité) et `Validation_Calculs/` (preuves, scripts, CSV). |

## À compléter avant remise

- Couverture et présentation : **noms des étudiants et de l'encadrant** (marqués `[à compléter]`).
- Remerciements : texte à rédiger.
- Dans Word : à l'ouverture, **accepter la mise à jour des champs** (table des matières, listes des figures et des tableaux, numéros de page). Sans cela, ces listes n'affichent pas leurs numéros de page.

## Ce qui est dans l'application, et ce qui est ajouté

Les analyses suivantes sont **calculées pour ce travail et ne figurent pas dans l'application** : WACC, indice de profitabilité, DRCI, ROI, ROIC, LLCR, PLCR, simulation de Monte Carlo de 10 000 tirages, optimisation de la structure, front de Pareto, scénarios pessimiste et optimiste, ESG, registre des risques et matrice de décision. Chacune est signalée comme telle dans le texte.

## Limites à connaître

- **Production au P50 seulement** : l'application n'a pas d'entrée P90 ; aucune valeur P90 sourcée n'a été trouvée.
- **CAPEX par équipement non fourni** : l'application ne le détaille pas ; la structure de coûts (CBS) est construite sur les postes réellement modélisés.
- **Aides** : GEFF III, ISTIDAMA vérifiés ; Tatwir Croissance Verte et PACT'Décarbonation restent « À vérifier » (pages officielles de Maroc PME illisibles par les outils). Aucune aide n'entre dans le cas de base.
- **Facteurs d'émission du réseau marocain** : sources secondaires, statut « À confirmer ».
- **Calibrage du montage recommandé** (75 % sur 12 ans) : résultat d'une optimisation ; l'accord d'une banque n'est pas vérifié.
- **Distributions du Monte Carlo** : hypothèses de travail, non étalonnées ; trois variantes mesurent leur effet.
- **Notation des risques et matrice de décision** : jugements qualitatifs de l'auteur, à valider.
- **Fichiers Word et PowerPoint** : structure vérifiée par lecture programmatique ; **non ouverts dans Word ni PowerPoint** (logiciels absents de la machine de production). Le PDF du rapport et celui de la présentation ont été contrôlés visuellement.
- **Non réalisé** : transitions Morph et Zoom et animations progressives (seul un fondu enchaîné est appliqué) ; D3.js, ECharts, Vega-Lite, Altair, Cytoscape.js, Three.js (graphiques réalisés avec matplotlib et Plotly) ; graphiques Word natifs (images insérées) ; bilan prévisionnel (non modélisé par l'application).
- **Texte de la section Soutenance du site** : deux affirmations statiques contredisaient les calculs (« le risque est bancaire, pas économique » ; covenant à 1,15x). Elles ne sont pas reprises dans ces documents. Elles ont été corrigées dans l'application le 13 décembre 2026 (commit `7a9d904`, anomalie A12 du rapport d'audit).
- **Bêta (0,90) et prime de risque (6,5 %)** : hypothèses du modèle, documentées depuis le 15 décembre 2026 dans le tableau des hypothèses du site (anomalie A5, commit `4ca26c7`) avec des repères Damodaran de janvier 2026, mais **non justifiées** : à 70 % de dette, le bêta est probablement sous-estimé (recalcul de Hamada : environ 1,3 à 1,6) et la VAN actionnaire en dépend fortement.

## Reproduire les chiffres

Tout chiffre vient de `_build/out/results.json`. Depuis `livrables/_build/` (Python 3.11, Node 22) :

```
python validate.py      # validation croisée du moteur
python data.py          # indicateurs, sensibilités, grille de structures, ESG   (≈ 6 min)
python mc.py            # Monte Carlo, 10 000 tirages, graine 20261213
python extra.py         # montage recalibré
python charts_a.py && python charts_b.py && python diagrams.py && python charts_html.py
python report_build.py  # rapport Word + PDF
python deck_build.py    # présentation PowerPoint + PDF
python audit_build.py   # rapport d'audit
python qa.py            # 19 contrôles de qualité
```

Les graphiques du PDF ne sont **pas** interactifs ; les versions interactives sont dans `03_Visualisations/HTML/`.

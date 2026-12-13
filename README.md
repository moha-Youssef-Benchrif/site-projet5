# Projet 5 — Financement d'une centrale photovoltaïque industrielle

Site de restitution du projet de semestre du module *Montage financier II*
(5e année Génie financier, EMSI Tanger). Douze sections : la problématique,
le lexique, les hypothèses sourcées, la chaîne de calcul, un tableau de bord
interactif, la comparaison des trois montages, les risques, la préparation de
la soutenance, le guide de travail, la note méthodologique et un diagnostic
de financement pour un autre site industriel (aides vérifiées, piste de montage).

## Livrables : rapport, présentation et validation

Le dossier [`livrables/`](livrables/Photovoltaic_Project_Finance/) regroupe
les documents produits à partir de ce site, sans en modifier le code :

| Livrable | Fichiers |
|---|---|
| Rapport (88 pages) | [PDF](livrables/Photovoltaic_Project_Finance/01_Rapport/01_Rapport_Montage_Financier_Photovoltaique.pdf) · [Word](livrables/Photovoltaic_Project_Finance/01_Rapport/01_Rapport_Montage_Financier_Photovoltaique.docx) |
| Présentation (39 diapositives) | [PDF](livrables/Photovoltaic_Project_Finance/02_Presentation/02_Presentation_Montage_Financier_Photovoltaique.pdf) · [PowerPoint](livrables/Photovoltaic_Project_Finance/02_Presentation/02_Presentation_Montage_Financier_Photovoltaique.pptx) |
| Audit de l'application (9 pages) | [PDF](livrables/Photovoltaic_Project_Finance/05_Validation/Rapport_Audit.pdf) |
| Visualisations (53 figures PNG et SVG, 6 pages HTML) | [dossier](livrables/Photovoltaic_Project_Finance/03_Visualisations/) |
| Captures de l'application (18) | [dossier](livrables/Photovoltaic_Project_Finance/04_Application_Screenshots/) |
| Validation des calculs | [dossier](livrables/Photovoltaic_Project_Finance/05_Validation/Validation_Calculs/) |

Le guide du dossier, [LISEZ-MOI.md](livrables/Photovoltaic_Project_Finance/LISEZ-MOI.md),
explique comment lire et régénérer ces pièces. Les scripts qui recalculent
chaque chiffre à partir du moteur du site sont dans [`livrables/_build/`](livrables/_build/).

## Lancer le site

Aucune dépendance, aucun outil de compilation. Ouvrir `index.html` dans un
navigateur suffit. Pour éviter toute restriction liée au protocole `file://` :

```bash
python3 -m http.server 8000
# puis http://localhost:8000
```

## Structure

```
index.html              page assemblée, liant les feuilles ci-dessous
assets/css/style.css    jetons de couleur (clair et sombre), typographie, mise en page
assets/js/01-data.js    glossaire (55 notions), tableau des hypothèses, bandes DSCR
assets/js/02-engine.js  le moteur de calcul : matrices horaires, scénarios, fonction engine()
assets/js/03-ui.js      lecture des curseurs, graphiques SVG, tableaux
assets/js/04-nav.js     navigation entre sections, sommaire, filtres
assets/js/05-views.js   chaîne de calcul, tornade, risques, liens profonds, appel final à render()
assets/js/06-diag.js    section 11 : diagnostic de financement (hors render(), chargé après)
src/*.html              fragments de corps, un par bloc de sections
build.py                assemble index.html et dist/site.html
dist/site.html          le site en un seul fichier autonome (partage, remise)
test.mjs                test de bout en bout (Playwright) : sections, liens, débordement, erreurs
livrables/              rapport, présentation, figures, captures, audit et validation des calculs
```

## Reconstruire

```bash
python3 build.py     # régénère index.html et dist/site.html depuis src/ et assets/
node test.mjs        # vérifie les douze sections, les liens profonds et la console
```

L'ordre des scripts est significatif : `05-views.js` appelle `render()` en
dernier et dépend des données définies par les scripts précédents. Si vous
ajoutez un script, ajoutez-le **avant** celui-là dans `SCRIPTS` (`build.py`),
sauf s'il ne participe pas à `render()`, comme `06-diag.js`.

## Ajouter une section

1. Créer `src/NN-nom.html` avec `<section class="view wrap" id="vNN" hidden>`.
2. L'ajouter à `BODY` dans `build.py`.
3. Ajouter `vNN` à `VIEWS` (`04-nav.js`) et une entrée à `TOC` (même fichier).
4. Ajouter un bouton dans le dock du bas, `nav.tabsnav` (`src/10-intro.html`), et
   éventuellement une icône dans le rail latéral `nav.rail` (même fichier, même `data-view`).
5. Ajouter `vNN:"slug"` à `SLUG` (`05-views.js`) pour le lien profond.

## D'où viennent les chiffres

Le moteur JavaScript (`02-engine.js`) est le portage du modèle Excel
`Modele_Projet5_PV.xlsx` ; les deux ont été réconciliés à moins de 2 DH près
sur l'ensemble des indicateurs. Les quatre entrées à remplacer avant remise
sont le productible, le CAPEX, les profils horaires et les conditions de
dette : voir la section « Note méthodologique » du site.

Le cadre réglementaire et fiscal a été vérifié au 14 octobre 2026 (loi 82-21,
décret 2-25-100 publié au BO 7489, décisions de l'ANRE, CGI 2026). Le cas
d'entreprise est fictif.

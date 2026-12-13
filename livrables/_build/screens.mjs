// Captures AUTHENTIQUES de l'application (dist/site.html, lecture seule) + fichier de legendes.
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';

const SITE = 'file:///C:/Users/User/Documents/site-projet5/dist/site.html';
const OUT = 'C:/Users/User/Documents/site-projet5/livrables/Photovoltaic_Project_Finance/04_Application_Screenshots';
const b = await chromium.launch({ executablePath: 'C:/Users/User/AppData/Local/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe' });
const ctx = await b.newContext({ viewport: { width: 1440, height: 1080 }, deviceScaleFactor: 2, colorScheme: 'light' });
const p = await ctx.newPage();
const errs = [];
p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
await p.goto(SITE); await p.waitForTimeout(1500);

const caps = [];
const params = () => p.evaluate(() => {
  const g = id => document.getElementById(id).value;
  return { puissance_kWc: +g('kwc'), productible_brut_kWh_kWc: +g('prodspec'), PR_pct: +g('pr'), CAPEX_DH_kWc: +g('capex'),
    consommation_GWh: +g('conso'), tarif_DH_kWh: +g('tarif'), quotite_pct: +g('quotite'), taux_pb: +g('taux'),
    maturite_ans: +g('maturite'), covenant_saisi_x: +g('dscrc') / 100, choc_production_pct: +g('chocp'), choc_tarif_pct: +g('choct'),
    choc_capex_pct: +g('chocc'), choc_taux_pb: +g('choci'),
    montage_actif: document.querySelector('.tabs [aria-selected="true"]').textContent.trim() };
});
const kpis = () => p.evaluate(() => [...document.querySelectorAll('#kpis .kpi')].map(k => k.querySelector('.k').textContent + ' = ' + k.querySelector('.v').textContent));
const verdict = () => p.evaluate(() => document.getElementById('vtitle').textContent + ' — ' + document.getElementById('vtext').textContent);

async function shot(dir, file, titre, legende, desc, sel, opts = {}) {
  const loc = typeof sel === 'string' ? p.locator(sel).first() : sel;      // null = fenetre courante
  if (loc && !opts.viewport) await loc.scrollIntoViewIfNeeded();
  else if (loc && opts.viewport) await loc.evaluate(e => e.scrollIntoView({ block: 'start' }));
  await p.waitForTimeout(250);
  const fp = path.join(OUT, dir, file);
  // la barre d'onglets flottante masquerait le bas des elements : elle est cachee pendant la capture
  await p.addStyleTag({ content: 'nav.tabsnav{visibility:hidden!important}' }).then(h => h.evaluate(n => n.id = '__hidedock')).catch(() => {});
  if (opts.viewport) await p.screenshot({ path: fp }); else await loc.screenshot({ path: fp });
  await p.evaluate(() => document.getElementById('__hidedock')?.remove());
  caps.push({ dossier: dir, fichier: file, titre, legende, description: desc, parametres: await params(),
              indicateurs_affiches: opts.noKpi ? undefined : await kpis(), verdict_affiche: opts.noKpi ? undefined : await verdict(), ...opts.extra });
}
const setv = (id, v) => p.evaluate(([i, x]) => { const e = document.getElementById(i); e.value = x; e.dispatchEvent(new Event('input')); }, [id, v]);
const go = id => p.evaluate(i => goTo(i), id).then(() => p.waitForTimeout(500));

// ---- Tableau de bord ---------------------------------------------------------------------
await go('v4');
await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(200);
await shot('Dashboard', '01_tableau_de_bord_vue_generale.png', 'Tableau de bord — vue générale',
  'Écran d’accueil du modèle vivant : choix du montage, verdict, huit indicateurs.',
  'Le montage A (corporate) est actif. Le verdict suit les bandes DSCR sourcées ; les indicateurs se recalculent à chaque mouvement de curseur.', null, { viewport: true });
await shot('Dashboard', '02_curseurs_projet_financement.png', 'Curseurs du projet et du financement',
  'Hypothèses modifiables : projet, financement, stress test, seuils de rupture.',
  'Quatorze curseurs pilotent le modèle ; le panneau « Seuils de rupture » affiche le tarif plancher, le CAPEX plafond et la baisse de production tolérée.', '.cols > div:first-child');
const cards = {
  '03_matrice_horaire.png': ['#heat', 'Matrice horaire 12 × 24 (énergie autoconsommée)', 'Heure moyenne du mois, cumul mensuel en kWh.', 'C’est la donnée brute dont sort le taux d’autoconsommation : minimum, heure par heure, entre production et consommation.'],
  '04_journee_type_juin.png': ['#ch_day', 'Journée type de juin', 'Production solaire, consommation de l’usine et zone autoconsommée.', 'Les deux courbes se superposent en juin : l’usine absorbe presque toute la production.'],
  '05_service_dette_cfads.png': ['#ch_cfads', 'CFADS et service de la dette sur 25 ans', 'Zone des flux disponibles et courbe du service.', 'Le service de la dette reste sous les CFADS sur toute la durée du prêt.'],
  '06_dscr_annuel.png': ['#ch_dscr', 'DSCR année par année', 'Barres du DSCR et trait du covenant saisi.', 'Chaque barre sous le trait est une année sous le covenant ; le creux de l’année 13 est le remplacement des onduleurs.'],
  '07_dimensionnement.png': ['#ch_size', 'VAN selon la puissance installée', 'Courbe de dimensionnement.', 'La VAN passe par un maximum : au-delà, l’énergie excédentaire part au tarif de rachat.'],
  '08_ciseau_tarifaire.png': ['#ch_scis', 'Le ciseau tarifaire', 'LCOE du solaire figé contre tarif réseau indexé.', 'L’écart entre les deux courbes est la valeur du projet.'],
  '09_production_mensuelle.png': ['#ch_mois', 'Production mensuelle : autoconsommée et excédentaire', 'Part autoconsommée (foncée) et excédent (claire).', 'L’arrêt d’août crée l’excédent le plus important de l’année.'],
};
for (const [f, [sel, t, l, d]] of Object.entries(cards))
  await shot('Dashboard', f, t, l, d, p.locator(sel).locator('xpath=ancestor::div[contains(@class,"chart-card")]'));

// ---- Modèle financier ----------------------------------------------------------------------
await go('v7');
await shot('Financial_Model', '10_chaine_de_calcul.png', 'Chaîne de calcul : du kWh au dirham',
  'Les douze étapes du modèle avec leurs valeurs vivantes.', 'Chaque étape affiche la valeur calculée par le moteur pour les paramètres courants.', '#chain', { extra: {} });
await go('v5');
await shot('Financial_Model', '11_comparaison_montages.png', 'Comparaison des trois montages',
  'Décomposition APV et treize indicateurs côte à côte.', 'La ligne « APV hors aide non accordée » classe les montages ; la note sous le tableau explique le retraitement du prêt vert.', 'section#v5', { viewport: true });
await go('v3');
await shot('Financial_Model', '12_hypotheses_et_sources.png', 'Hypothèses et sources',
  'Tableau des hypothèses avec statut (réel, hypothèse, fictif, à vérifier).', 'Chaque ligne porte sa source et sa date de consultation.', 'section#v3', { viewport: true, noKpi: true });
await go('v4');

// ---- Simulation -----------------------------------------------------------------------------
await shot('Simulation', '13_tornade.png', 'Diagramme en tornade (VAN actionnaire)',
  'Cinq variables testées à la baisse et à la hausse.', 'Le prix de l’électricité domine ; le taux d’intérêt arrive en dernier.', p.locator('#ch_torn').locator('xpath=ancestor::div[contains(@class,"chart-card")]'));
await p.click('#mcrun'); await p.waitForTimeout(2500);
const mcs = await p.evaluate(() => document.getElementById('mcstats').innerText.replace(/\s+/g, ' '));
await shot('Simulation', '14_monte_carlo_application.png', 'Simulation de Monte Carlo intégrée à l’application',
  'Distribution de la VAN sur 2 000 tirages.', 'Tirages uniformes non reproductibles (Math.random) : les valeurs changent à chaque exécution.',
  p.locator('#ch_mc').locator('xpath=ancestor::div[contains(@class,"chart-card")]'), { extra: { statistiques_affichees: mcs } });
await setv('chocp', 15); await setv('choct', 20);
await p.evaluate(() => window.scrollTo(0, 0));
await shot('Simulation', '15_stress_test_production_tarif.png', 'Stress test : production −15 %, tarif −20 %',
  'Choc imposé de l’épreuve finale.', 'Le verdict indique « Choc imposé » et le DSCR de base ; la simulation est réversible, ce n’est pas une prévision.', null, { viewport: true });
await setv('chocp', 0); await setv('choct', 0);
await p.click('#sc2'); await p.waitForTimeout(400); await p.evaluate(() => window.scrollTo(0, 0));
await shot('Simulation', '16_montage_B_spv.png', 'Montage B (SPV)', 'Même projet, conditions de financement de la société de projet.',
  'DSCR minimum au creux de l’année 13 (remplacement des onduleurs).', null, { viewport: true });
await p.click('#sc1');
await go('v8');
await shot('Financial_Model', '17_risques.png', 'Risques et atténuations', 'Cartographie des risques et leviers de réajustement.', 'Matrice qualitative du cas d’étude.', 'section#v8', { viewport: true, noKpi: true });
await go('v11');
await p.fill('#d_facture', '550000'); await p.fill('#d_surface', '15000'); await p.fill('#d_ville', 'Tanger');
await p.click('#diagform button[type=submit]'); await p.waitForTimeout(500);
const dk = await p.$$eval('#d_kpis .kpi', ks => ks.map(k => k.querySelector('.k').textContent + ' = ' + k.querySelector('.v').textContent));
await shot('Simulation', '18_diagnostic_de_financement.png', 'Diagnostic de financement (section 11)', 'Ordre de grandeur, aides applicables et piste de montage pour un autre site.',
  'Le même moteur est appliqué à un autre site industriel ; les aides sont affichées avec leur statut.', 'section#v11', { viewport: true, noKpi: true,
  extra: { parametres: { secteur: 'Agro-industrie', ville: 'Tanger', facture_mensuelle_DH_HT: 550000, surface_m2: 15000, type_de_surface: 'Toiture industrielle',
                          objectif: 'Réduire la facture', chiffre_d_affaires: '10 à 175 MDH', effectif: 'moins de 250 salariés' }, indicateurs_affiches: dk } });

fs.writeFileSync(path.join(OUT, 'legendes_captures.json'), JSON.stringify(caps, null, 1));
console.log(caps.length, 'captures ;', errs.length ? 'ERREURS: ' + errs.join(' | ') : 'aucune erreur console');
await b.close();

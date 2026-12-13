// Pont lecture seule vers le moteur de l'application (assets/js/01-data.js + 02-engine.js).
// Le moteur est charge tel quel dans un contexte vm : aucune copie, aucune modification.
// Usage : node jsengine.mjs < requete.json > reponse.json
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = f => fs.readFileSync(path.join(ROOT, 'assets', 'js', f), 'utf8');
const src = read('01-data.js') + '\n' + read('02-engine.js') + `
;globalThis.__api={engine,SCEN,irr,dscrBand,sansAide,classement,DSCR_BANDS,HYPO,GLOSSAIRE,AIDES,PROD,CONS,
 K:{N,IS,R,KE,TAUX_MARCHE,PLAFOND,TURD,RACHAT_P,RACHAT_HP,DUREE_AMORT,AN_REMPL,OM,ASSUR,IDX_OM,IDX_TARIF,
    PERTE1,DEGR,ETUDES,TVA,COUT_REMPL,RATIO_P,RATIO_HC}};`;
const ctx = vm.createContext({ console });
vm.runInContext(src, ctx, { filename: 'moteur.js' });
const A = ctx.__api;

const num = v => (typeof v === 'number' && !isFinite(v) ? '__NONFINITE__' : v);
const clean = o => JSON.parse(JSON.stringify(o, (k, v) => num(v)));

const req = JSON.parse(fs.readFileSync(0, 'utf8'));
const scenOf = s => {                       // {index, over} ou scenario complet
  if (s && s.index !== undefined) return Object.assign({}, A.SCEN[s.index], s.over || {});
  return s;
};
const pick = (r, fields) => {
  if (!fields) return r;
  const o = {};
  for (const f of fields) o[f] = f.includes('.') ? f.split('.').reduce((a, k) => a && a[k], r) : r[f];
  return o;
};
let out;
if (req.op === 'constants') {
  out = { K: A.K, SCEN: A.SCEN, PROD: A.PROD, CONS: A.CONS, DSCR_BANDS: A.DSCR_BANDS, HYPO: A.HYPO, AIDES: A.AIDES };
} else if (req.op === 'batch') {
  out = req.items.map(it => {
    const r = A.engine(it.p, scenOf(it.sc));
    return pick(r, it.fields || req.fields);
  });
} else if (req.op === 'classement') {
  out = A.classement(req.p).map(x => ({ i: x.i, apv: x.apv }));
} else throw new Error('op inconnue : ' + req.op);
process.stdout.write(JSON.stringify(clean(out)));

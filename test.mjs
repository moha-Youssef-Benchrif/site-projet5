import { chromium } from '/home/claude/.npm-global/lib/node_modules/playwright/index.mjs';
const b = await chromium.launch();
const p = await b.newPage();
const errs = [];
p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
p.on('pageerror', e => errs.push('PAGEERROR: ' + e.message));
await p.goto('file:///home/claude/site-projet5/dist/site.html');
await p.waitForTimeout(1200);
const views = ['v0','v1','v2','v3','v7','v4','v5','v8','v9','v6','v10','v11'];
const report = [];
for (const v of views) {
  await p.evaluate(id => goTo(id), v);
  await p.waitForTimeout(350);
  const r = await p.evaluate(id => {
    const s = document.getElementById(id);
    const vis = s && !s.hidden;
    const h2 = s ? (s.querySelector('h2.sec')?.textContent.trim() || '?') : 'ABSENT';
    const cur = document.querySelector('nav.tabsnav button[aria-current="true"]')?.dataset.view;
    return { vis, h2, cur, hash: location.hash,
             txt: s ? s.innerText.replace(/\s+/g,' ').length : 0,
             svgEmpty: s ? [...s.querySelectorAll('svg')].filter(x=>x.children.length<2).length : 0,
             svgs: s ? s.querySelectorAll('svg').length : 0 };
  }, v);
  report.push(`${v.padEnd(4)} ${r.vis?'ok ':'HIDDEN'} nav=${(r.cur||'-').padEnd(4)} ${String(r.hash).padEnd(16)} ${String(r.txt).padStart(6)} car  svg=${r.svgs}${r.svgEmpty?' VIDES:'+r.svgEmpty:''}  ${r.h2}`);
}
console.log(report.join('\n'));
const nav = await p.evaluate(()=>document.querySelectorAll('nav.tabsnav button').length);
const toc = await p.evaluate(()=>document.querySelectorAll('#toc li').length);
console.log(`\nboutons nav = ${nav} | entrees sommaire = ${toc}`);
// liens profonds
for (const h of ['#soutenance','#methodologie','#tableaudebord']) {
  await p.goto('file:///home/claude/site-projet5/dist/site.html' + h);
  await p.waitForTimeout(500);
  const id = await p.evaluate(()=>[...document.querySelectorAll('.view')].find(s=>!s.hidden)?.id);
  console.log(`lien ${h.padEnd(15)} -> ${id}`);
}
// mobile
await p.setViewportSize({width:390,height:844});
await p.goto('file:///home/claude/site-projet5/dist/site.html#soutenance');
await p.waitForTimeout(600);
const ovf = await p.evaluate(()=>document.documentElement.scrollWidth - window.innerWidth);
console.log(`debordement horizontal a 390px = ${ovf}px`);
console.log(errs.length ? '\nERREURS:\n' + errs.join('\n') : '\naucune erreur console');
await b.close();

import { chromium } from 'playwright-core';
import fs from 'node:fs';
const dir = 'C:/Users/User/Documents/site-projet5/livrables/Photovoltaic_Project_Finance/03_Visualisations/HTML';
const b = await chromium.launch({ executablePath: 'C:/Users/User/AppData/Local/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe', args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1200, height: 700 }, offline: true });
for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.html'))) {
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('req ' + r.url().slice(0, 60)));
  await p.goto('file:///' + dir + '/' + f); await p.waitForTimeout(1500);
  const n = await p.evaluate(() => ({ plots: document.querySelectorAll('.js-plotly-plot').length, traces: (document.querySelector('.js-plotly-plot')?.data || []).length }));
  console.log(f.padEnd(28), JSON.stringify(n), errs.length ? 'ERREURS ' + errs.join(' | ') : 'ok hors ligne');
  await p.close();
}
await b.close();

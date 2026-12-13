// HTML -> PDF avec Chromium headless (marges de page CSS, signets, PDF balise)
import { chromium } from 'playwright-core';
import path from 'node:path';
const [html, pdf] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: 'C:/Users/User/AppData/Local/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe',
  args: ['--allow-file-access-from-files'] });
const p = await b.newPage();
await p.goto('file:///' + path.resolve(html).replace(/\\/g, '/'), { waitUntil: 'load' });
await p.evaluate(() => document.fonts.ready);
await p.waitForTimeout(400);
await p.pdf({ path: path.resolve(pdf), preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
await b.close();

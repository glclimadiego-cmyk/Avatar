#!/usr/bin/env node
// Schemi che «compaiono a pezzi, mentre la voce li nomina».
// Dai sorgenti HTML degli schemi (Asset_Grafici/sorgenti_html) si ricavano i blocchi (carte, passi, colonne)
// e si fotografa lo schema con 0, 1, 2 … blocchi visibili; il titolo dello schema resta sempre.
// Uscita: output/<corso>/pezzi/<schema>/k.png e pezzi.json con il testo di ogni blocco (per accenderlo quando la voce lo nomina).
//   CORSO=<corso> node pipeline/schemi_a_pezzi.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CORSO = process.env.CORSO; if (!CORSO) { console.error('manca CORSO'); process.exit(1); }
const SRC = path.join(ROOT, 'corsi', CORSO, 'materiale', process.env.SRC || 'Asset_Grafici', 'sorgenti_html');
const OUT = path.join(ROOT, 'output', CORSO, 'pezzi');

function pezzi() {
  const vis = e => e.innerText.trim().length > 0 || e.querySelector('img,svg');
  const out = [];
  const contenitore = (c, depth) => {
    if (c.classList.contains('riga') || c.classList.contains('griglia')) return true;
    if (['carta', 'passo', 'pill', 'col'].some(k => c.classList.contains(k))) return false;
    const kids = [...c.children].filter(x => vis(x) && getComputedStyle(x).display !== 'inline');
    return depth < 2 && kids.length >= 2 && getComputedStyle(c).display !== 'inline';
  };
  const walk = (el, depth) => {
    for (const c of el.children) {
      if (['H1', 'H2', 'STYLE', 'SCRIPT'].includes(c.tagName)) continue;
      if (contenitore(c, depth)) walk(c, depth + 1); else out.push(c);
    }
  };
  walk(document.body, 0);
  const gruppi = []; let attesa = [];
  for (const e of out) {   // frecce e decorazioni senza parole vanno col blocco che segue
    const t = e.innerText.replace(/\s+/g, ' ').trim();
    if (t.replace(/[^\p{L}\p{N}]/gu, '').length < 3) { attesa.push(e); continue; }
    gruppi.push({ els: [...attesa, e], testo: t }); attesa = [];
  }
  if (attesa.length && gruppi.length) gruppi[gruppi.length - 1].els.push(...attesa);
  window.__gruppi = gruppi;
  return gruppi.map(g => g.testo);
}
function mostra(k) { window.__gruppi.forEach((g, i) => g.els.forEach(e => { e.style.transition = 'none'; e.style.opacity = i < k ? '1' : '0'; })); }

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const indice = {};
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 860, height: 559 }, deviceScaleFactor: 3 });
  for (const f of fs.readdirSync(SRC).filter(x => /^([a-z0-9]+-)?(schema|nuovo)-.*\.html$/.test(x)).sort()) {
    const nome = f.replace(/\.html$/, '');
    await pg.goto('file://' + path.join(SRC, f)); await pg.waitForTimeout(150);
    const testi = await pg.evaluate(pezzi);
    if (testi.length < 2 || testi.length > 12) { indice[nome] = { pezzi: [], nota: testi.length + ' blocchi: resta intero' }; continue; }
    const d = path.join(OUT, nome); fs.mkdirSync(d, { recursive: true });
    for (let k = 0; k <= testi.length; k++) { await pg.evaluate(mostra, k); await pg.screenshot({ path: path.join(d, k + '.png') }); }
    indice[nome] = { pezzi: testi }; console.log(nome, testi.length, 'blocchi');
  }
  await br.close();
  const fj = path.join(OUT, 'pezzi.json'); const vecchio = fs.existsSync(fj) ? JSON.parse(fs.readFileSync(fj)) : {};
  fs.writeFileSync(fj, JSON.stringify(Object.assign(vecchio, indice), null, 1));
})();

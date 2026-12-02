#!/usr/bin/env node
'use strict';
/* Previsão rápida: tira 3 capturas (leitura, contagem, revelação) de cada exemplo, nos 2 formatos.
   Uso: node scripts/previa.js [modelo ...]      (sem argumentos = todos)  → previews/modelo_XX_FORMATO_{1,2,3}.png */
const fs = require('fs'), path = require('path');
const { validar, MODELOS } = require('../src/engine/validator');
const { construir } = require('../src/engine/timeline');
const RAIZ = path.resolve(__dirname, '..');
const T = { '16x9': [1920, 1080], '9x16': [1080, 1920] };
(async () => {
  const so = process.argv.slice(2).map(Number);
  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  const ficheiros = fs.readdirSync(path.join(RAIZ, 'data')).filter((f) => f.endsWith('_exemplo.json') && !f.startsWith('video_mestre')).sort();
  fs.mkdirSync(path.join(RAIZ, 'previews'), { recursive: true });
  for (const fn of ficheiros) {
    const v = JSON.parse(fs.readFileSync(path.join(RAIZ, 'data', fn), 'utf8'));
    if (so.length && !so.includes(v.modelo)) continue;
    const r = validar(v); if (!r.ok) { console.log('✖ inválido', fn, r.erros); continue; }
    if (v.modelo === 1) continue;
    const tl = construir(v);
    const dir = path.join(RAIZ, 'src', 'templates', MODELOS[v.modelo]);
    const sprite = fs.readFileSync(path.join(RAIZ, 'assets', 'marca', 'corujinha_sprite.html'), 'utf8');
    for (const f of ['16x9', '9x16']) {
      const [W, H] = T[f];
      const tmp = path.join(dir, `_prev_${f}.html`);
      fs.writeFileSync(tmp, fs.readFileSync(path.join(dir, 'index.html'), 'utf8').replace('<!--CORUJINHA_SPRITE-->', sprite));
      const page = await browser.newPage({ viewport: { width: W, height: H } });
      const erros = [];
      page.on('pageerror', (e) => erros.push(e.message));
      await page.addInitScript(([a, b]) => { window.VIDEO = a; window.TIMELINE = b; }, [v, tl]);
      await page.goto('file://' + tmp + '?f=' + f);
      await page.waitForFunction('window.__pronto === true');
      await page.evaluate(() => document.fonts.ready); await page.evaluate(() => window.__imagensProntas);
      const it = Math.min(1, v.conteudo.length - 1);
      const L = tl.fases.find((x) => x.tipo === 'leitura' && x.item === it), C = tl.fases.find((x) => x.tipo === 'contagem' && x.item === it), R = tl.fases.find((x) => x.tipo === 'revelacao' && x.item === it);
      const instantes = [L.ini + (L.fim - L.ini) * 0.85, C.ini + (C.fim - C.ini) * 0.5, R.ini + 1400];
      for (let k = 0; k < 3; k++) {
        await page.evaluate((t) => window.renderAt(t), instantes[k]);
        await page.screenshot({ path: path.join(RAIZ, 'previews', `modelo_${String(v.modelo).padStart(2, '0')}_${f}_${k + 1}.png`) });
      }
      fs.rmSync(tmp, { force: true });
      console.log(`${erros.length ? '✖' : '✔'} modelo ${v.modelo} ${f}` + (erros.length ? ' ERROS: ' + erros.join(' | ') : ''));
      await page.close();
    }
  }
  await browser.close();
})();

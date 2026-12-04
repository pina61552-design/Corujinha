#!/usr/bin/env node
'use strict';
/* Teste rápido: capturas dos 5 fundos (durante uma pergunta) e do fecho 3D do YouTube (vários instantes). Uso: node scripts/testar_fundos_fecho.js */
const fs = require('fs'), path = require('path');
const { construir } = require('../src/engine/timeline');
const { MODELOS } = require('../src/engine/validator');
const RAIZ = path.resolve(__dirname, '..');
(async () => {
  const { chromium } = require('playwright');
  const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const base = JSON.parse(fs.readFileSync(path.join(RAIZ, 'data', 'multipla_exemplo.json'), 'utf8'));
  const dir = path.join(RAIZ, 'src', 'templates', MODELOS[base.modelo]);
  const sprite = fs.readFileSync(path.join(RAIZ, 'assets', 'marca', 'corujinha_sprite.html'), 'utf8');
  fs.mkdirSync(path.join(RAIZ, 'previews'), { recursive: true });
  const casos = [['aurora', 'short'], ['grelha', 'short'], ['raios', 'short'], ['ondas', 'short'], ['hexagonos', 'short']];
  for (const [estilo] of casos) {
    for (const fmt of ['9x16', '16x9']) {
      const v = JSON.parse(JSON.stringify(base)); v.fundo_estilo = estilo; v.fecho = 'youtube'; v.lingua_ecra = 'pt-BR';
      const tl = construir(v);
      const [W, H] = fmt === '16x9' ? [1920, 1080] : [1080, 1920];
      const tmp = path.join(dir, `_t_${fmt}.html`);
      fs.writeFileSync(tmp, fs.readFileSync(path.join(dir, 'index.html'), 'utf8').replace('<!--CORUJINHA_SPRITE-->', sprite));
      const page = await browser.newPage({ viewport: { width: W, height: H } });
      page.on('pageerror', (e) => console.error('erro:', e.message));
      page.on('console', (m) => { if (m.type() === 'error') console.error('console:', m.text()); });
      await page.addInitScript(([vv, tt]) => { window.VIDEO = vv; window.TIMELINE = tt; }, [v, tl]);
      await page.goto('file://' + tmp + '?f=' + fmt);
      await page.waitForFunction('window.__pronto === true');
      await page.evaluate(() => window.__imagensProntas || true);
      await page.evaluate(() => document.fonts.ready);
      const fCont = tl.fases.find((x) => x.tipo === 'contagem');
      await page.evaluate((t) => window.renderAt(t), fCont.ini + 2500);
      await page.screenshot({ path: path.join(RAIZ, 'previews', `fundo_${estilo}_${fmt}.png`) });
      if (estilo === 'aurora') {
        const fim = tl.fases.find((x) => x.tipo === 'final');
        for (const s of [0.5, 1.6, 2.3, 3.4, 5.0]) {
          await page.evaluate((t) => window.renderAt(t), fim.ini + s * 1000);
          await page.screenshot({ path: path.join(RAIZ, 'previews', `fecho3d_${fmt}_${String(s).replace('.', '_')}s.png`) });
        }
      }
      await page.close(); fs.unlinkSync(tmp);
    }
  }
  await browser.close(); console.log('ok');
})();

#!/usr/bin/env node
'use strict';
/* Capa do vídeo (PNG 1080x1920 para Reels do Facebook).
   Uso: node scripts/capa.js data/<video>.json  → output/capas/<video_id>.png
   Usa capa.texto, capa.imagem (opcional: se faltar, usa o fundo do tema) e capa.cor.
   Tudo dentro das zonas seguras (250 px em cima e em baixo). */
const fs = require('fs'), path = require('path');
const { validar, MODELOS } = require('../src/engine/validator');
const { construir } = require('../src/engine/timeline');
const RAIZ = path.resolve(__dirname, '..');
(async () => {
  const f = process.argv[2];
  if (!f) { console.error('Uso: node scripts/capa.js data/<video>.json'); process.exit(2); }
  const v = JSON.parse(fs.readFileSync(f, 'utf8'));
  const r = validar(v); if (!r.ok) { console.error('JSON inválido', r.erros); process.exit(1); }
  const tl = construir(v);
  const dir = path.join(RAIZ, 'src', 'templates', MODELOS[v.modelo]);
  const sprite = fs.readFileSync(path.join(RAIZ, 'assets', 'marca', 'corujinha_sprite.html'), 'utf8');
  const tmp = path.join(dir, '_capa.html');
  fs.writeFileSync(tmp, fs.readFileSync(path.join(dir, 'index.html'), 'utf8').replace('<!--CORUJINHA_SPRITE-->', sprite));
  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript(([a, b]) => { window.VIDEO = a; window.TIMELINE = b; }, [v, tl]);
  await page.goto('file://' + tmp + '?f=9x16');
  await page.waitForFunction('window.__pronto === true');
  await page.evaluate(() => document.fonts.ready);
  const img = v.capa.imagem && fs.existsSync(path.join(RAIZ, v.capa.imagem)) ? 'file://' + path.join(RAIZ, v.capa.imagem) : '';
  await page.evaluate(([capa, tema, img]) => {
    const st = document.getElementById('stage');
    const d = document.createElement('div');
    d.style.cssText = 'position:absolute;inset:0;z-index:50;overflow:hidden;font-family:Inter,sans-serif;color:#fff;background:radial-gradient(ellipse at 50% 30%,#5b21b6,#0F172A 70%)';
    d.innerHTML =
      (img ? '<img src="' + img + '" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:saturate(1.15)">' : '') +
      '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,23,42,.55),rgba(15,23,42,.05) 35%,rgba(15,23,42,.85) 100%)"></div>' +
      '<div style="position:absolute;left:60px;right:60px;top:270px;display:flex;justify-content:center"><span style="background:' + capa.cor + ';color:#1b2540;font-weight:900;font-size:44px;letter-spacing:.12em;padding:14px 34px;border-radius:40px;box-shadow:0 10px 30px rgba(0,0,0,.45)">QUIZ · ' + String(tema).toUpperCase() + '</span></div>' +
      '<div style="position:absolute;left:50px;right:50px;top:470px;text-align:center;font-weight:900;line-height:1.02;letter-spacing:-.02em;font-size:150px;color:' + capa.cor + ';text-shadow:0 10px 0 rgba(0,0,0,.35),0 16px 50px rgba(0,0,0,.7)">' + capa.texto + '</div>' +
      '<div id="cc" style="position:absolute;left:50%;top:1030px;width:520px;height:430px;margin-left:-260px">' + document.querySelector('.corujinha-canto') .innerHTML.replace('#owlN', '#owlP') + '</div>' +
      '<div style="position:absolute;left:60px;right:60px;top:1500px;text-align:center;font-weight:900;font-size:60px;text-shadow:0 6px 26px rgba(0,0,0,.7)">' + (window.VIDEO.lingua_ecra === 'pt-BR' ? 'Você tem' : 'Tens') + ' <span style="color:' + capa.cor + '">5 segundos</span> por pergunta!</div>';
    st.appendChild(d);
    d.querySelector('svg').style.cssText = 'width:100%;height:100%;overflow:visible;filter:drop-shadow(0 22px 30px rgba(0,0,0,.55))';
  }, [v.capa, v.tema, img]);
  fs.mkdirSync(path.join(RAIZ, 'output', 'capas'), { recursive: true });
  const out = path.join(RAIZ, 'output', 'capas', v.video_id + '.png');
  await page.screenshot({ path: out });
  await browser.close(); fs.unlinkSync(tmp);
  console.log('✅ capa:', path.relative(RAIZ, out));
})();

#!/usr/bin/env node
'use strict';
/* =====================================================================
   QUIZ FACTORY · renderer.js
   JSON → valida → timeline → desenha cada fotograma → MP4 (sem som por agora).
   Uso:
     node src/engine/renderer.js data/multipla_exemplo.json --formato 9x16
       [--saida output/9x16/quiz_001.mp4] [--de 52] [--ate 60] [--audio voz.mp3]
   Se a validação falhar, NÃO renderiza (regra de ouro).
   ===================================================================== */
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const { once } = require('events');
const { validar, MODELOS } = require('./validator');
const { construir } = require('./timeline');

const RAIZ = path.resolve(__dirname, '..', '..');
const TAMANHOS = { '16x9': [1920, 1080], '9x16': [1080, 1920] };

function args(argv) {
  const a = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i].startsWith('--')) { a[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; } else a._.push(argv[i]);
  }
  return a;
}

/* Quantos fotogramas desenhar de verdade. O resto repete o anterior.
   Parado = 10/s · animações (1 s após cada mudança, abertura e final) = 30/s · contagem = 15/s */
function fpsEm(t, tl) {
  const f = tl.fases.slice().reverse().find((x) => t >= x.ini) || tl.fases[0];
  if (f.tipo === 'abertura' || f.tipo === 'final') return 30;
  if (f.tipo === 'contagem') return [6, 7, 9].includes(tl.modelo) ? 30 : 15;   // zoom, bandeiras e logotipo mexem sempre
  return t - f.ini < 1000 ? 30 : 10;
}

async function main() {
  const a = args(process.argv.slice(2));
  const ficheiro = a._[0];
  if (!ficheiro) { console.error('Uso: node src/engine/renderer.js data/<video>.json --formato 16x9|9x16'); process.exit(2); }
  const video = JSON.parse(fs.readFileSync(ficheiro, 'utf8'));

  /* 1) validar: se falhar, PARA */
  const r = validar(video);
  r.avisos.forEach((m) => console.log('aviso: ' + m));
  if (!r.ok) { console.error('❌ JSON inválido, não vou renderizar:'); r.erros.forEach((m) => console.error('   ' + m)); process.exit(1); }

  const formato = String(a.formato || video.formato[0]).replace(':', 'x');
  if (!TAMANHOS[formato]) { console.error('--formato tem de ser 16x9 ou 9x16'); process.exit(2); }
  if (!video.formato.map((f) => f.replace(':', 'x')).includes(formato)) console.log(`aviso: o JSON não lista o formato ${formato}.`);
  const [W, H] = TAMANHOS[formato];

  /* 2) timeline (usa os tempos reais do áudio se existirem) */
  let marcas = null;
  const fm = path.join(RAIZ, 'data', video.video_id + '.marcas.json');
  if (fs.existsSync(fm)) marcas = JSON.parse(fs.readFileSync(fm, 'utf8'));
  const tl = construir(video, { marcas });
  tl.avisos.forEach((m) => console.log('aviso: ' + m));
  fs.mkdirSync(path.join(RAIZ, 'output', 'timeline'), { recursive: true });
  fs.writeFileSync(path.join(RAIZ, 'output', 'timeline', `${video.video_id}.timeline.json`), JSON.stringify(tl, null, 2));

  const duracaoMs = a.ate ? Math.min(tl.duracao_ms, parseFloat(a.ate) * 1000) : tl.duracao_ms;
  const saida = path.resolve(RAIZ, a.saida || path.join('output', formato, `${video.video_id}.mp4`));
  fs.mkdirSync(path.dirname(saida), { recursive: true });

  /* 3) página: o template + sprite da Corujinha */
  const dirTpl = path.join(RAIZ, 'src', 'templates', MODELOS[video.modelo]);
  let htmlTpl = path.join(dirTpl, 'index.html');
  /* imagem opcional por pergunta: se alguma pergunta tiver imagem (ou imagem_prompt), usa index_imagem.html quando existir */
  const htmlImg = path.join(dirTpl, 'index_imagem.html');
  if (fs.existsSync(htmlImg) && (video.conteudo || []).some((q) => q && (q.imagem || q.imagem_prompt))) htmlTpl = htmlImg;
  if (!fs.existsSync(htmlTpl)) { console.error(`❌ O template do modelo ${video.modelo} (${MODELOS[video.modelo]}) ainda não existe.`); process.exit(1); }
  const sprite = fs.readFileSync(path.join(RAIZ, 'assets', 'marca', 'corujinha_sprite.html'), 'utf8');
  const tmp = path.join(dirTpl, `_render_${formato}.html`);
  fs.writeFileSync(tmp, fs.readFileSync(htmlTpl, 'utf8').replace('<!--CORUJINHA_SPRITE-->', sprite));

  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  page.on('pageerror', (e) => console.error('erro na página:', e.message));
  const ffala = path.join(RAIZ, 'data', video.video_id + '.fala.json');
  const fala = fs.existsSync(ffala) ? JSON.parse(fs.readFileSync(ffala, 'utf8')) : null;
  await page.addInitScript(([v, t, fl]) => { window.VIDEO = v; window.TIMELINE = t; window.FALA = fl; }, [video, tl, fala]);
  await page.goto('file://' + tmp + '?f=' + formato);
  await page.waitForFunction('window.__pronto === true');
  if (a['sem-coruja']) await page.addStyleTag({ content: '.cj{visibility:hidden!important}' +
    '.stage[data-formato="9x16"] .faixa{margin-right:480px!important}' +
    '.stage[data-formato="9x16"] .progresso{padding-right:480px!important}' +
    '.stage[data-formato="9x16"] .boa{right:auto!important;left:440px!important}' +
    '.stage[data-formato="9x16"] .cena{padding-bottom:calc(var(--base) + 760px)!important}' +
    '.stage[data-formato="16x9"] .layout{grid-template-areas:"header header" "pergunta lado" "opcoes lado" "revelacao ."!important}' +
    '.stage[data-formato="16x9"] .boa{top:auto!important;bottom:360px!important;right:430px!important}' +
    '.stage[data-formato="16x9"] .cena{padding-bottom:calc(var(--base) + 420px)!important}' });   // o Corujinha animado é posto por cima (rig)
  if (a['sem-coruja'] && video.categoria === 'longo') await page.addStyleTag({ content:
    '.stage[data-formato="9x16"] .opcoes .opcao:nth-child(4){margin-right:440px!important}' });   // a opcao D fica ao lado da coruja animada
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => window.__imagensProntas || true);   // imagens carregadas antes do 1.º fotograma

  /* 4) ffmpeg recebe os fotogramas por tubo (sem ficheiros temporários) */
  const ff = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-'];
  const durS = (duracaoMs - (a.de ? parseFloat(a.de) * 1000 : 0)) / 1000;
  const ficMusica = path.join(RAIZ, 'assets', 'musica', `${video.musica}.mp3`);
  const temMusica = !a['sem-musica'] && video.musica && fs.existsSync(ficMusica);
  if (a.audio) ff.push('-i', path.resolve(a.audio));                       // entrada 1: voz
  if (temMusica) ff.push('-stream_loop', '-1', '-i', ficMusica);           // música em loop
  ff.push('-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30');
  if (temMusica) {
    const iM = a.audio ? 2 : 1, db = video.musica_db ?? -18;
    /* a música fica `-musica_db` dB abaixo da voz (voz a -16 LUFS) e baixa mais enquanto a voz fala */
    const fMusica = `[${iM}:a]loudnorm=I=${-16 + db}:TP=-3:LRA=7,afade=t=in:d=1,afade=t=out:st=${Math.max(0, durS - 2).toFixed(2)}:d=2[m]`;
    const fim_ = a.audio
      ? `[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,asplit=2[v][sc];${fMusica};[m][sc]sidechaincompress=threshold=0.02:ratio=4:attack=20:release=400[md];[v][md]amix=inputs=2:duration=first:normalize=0[aud]`
      : fMusica.replace('[m]', '[aud]');
    ff.push('-filter_complex', fim_, '-map', '0:v', '-map', '[aud]', '-c:a', 'aac', '-b:a', '192k', '-t', durS.toFixed(3));
  } else if (a.audio) ff.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
  ff.push('-movflags', '+faststart', saida);
  const enc = spawn('ffmpeg', ff, { stdio: ['pipe', 'inherit', 'inherit'] });
  const fim = once(enc, 'close');

  const ticks = Math.round(duracaoMs / (1000 / 30));
  const k0 = a.de ? Math.round(parseFloat(a.de) * 30) : 0;
  let proxima = 0, buf = null, capturados = 0, ultimoPct = -1;
  const t0 = Date.now();
  for (let k = k0; k < ticks; k++) {
    const t = k * (1000 / 30);
    if (t >= proxima || !buf) {
      await page.evaluate((x) => window.renderAt(x), t);
      buf = await page.screenshot({ type: 'jpeg', quality: 92 });
      proxima = t + 1000 / fpsEm(t, tl) - 1;
      capturados++;
    }
    if (!enc.stdin.write(buf)) await once(enc.stdin, 'drain');
    const pct = Math.floor(((k - k0) / Math.max(1, ticks - k0)) * 10) * 10;
    if (pct !== ultimoPct) { ultimoPct = pct; console.log(`  ${pct}%  (${((Date.now() - t0) / 1000).toFixed(0)} s)`); }
  }
  enc.stdin.end();
  const [codigo] = await fim;
  await browser.close();
  fs.rmSync(tmp, { force: true });
  if (codigo !== 0) { console.error('❌ O ffmpeg falhou.'); process.exit(1); }
  const seg = ((Date.now() - t0) / 1000).toFixed(0);
  console.log(`✅ ${path.relative(RAIZ, saida)}  ${((ticks - k0) / 30).toFixed(1)} s de vídeo, ${capturados}/${ticks} fotogramas desenhados, ${seg} s de trabalho, ${(fs.statSync(saida).size / 1e6).toFixed(1)} MB`);
}
main().catch((e) => { console.error(e); process.exit(1); });

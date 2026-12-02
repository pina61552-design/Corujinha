#!/usr/bin/env node
'use strict';
/* Divide o video em troços para renderizar em paralelo no GitHub Actions.
   Uso: node scripts/matriz.js data/quiz_016.json [formato] [troco_s=15] [ate_s]
   Escreve no stdout a matriz JSON e a duração. */
const fs = require('fs'), path = require('path');
const { construir } = require('../src/engine/timeline');
const f = process.argv[2], troco = parseFloat(process.argv[4] || '15'), ate = process.argv[5] ? parseFloat(process.argv[5]) : null;
const video = JSON.parse(fs.readFileSync(f, 'utf8'));
const fm = path.join(__dirname, '..', 'data', video.video_id + '.marcas.json');
const tl = construir(video, { marcas: fs.existsSync(fm) ? JSON.parse(fs.readFileSync(fm, 'utf8')) : null });
const total = Math.min(tl.duracao_ms / 1000, ate || 1e9);
const include = [];
for (let i = 0, de = 0; de < total - 0.01; i++, de += troco) include.push({ i, de, ate: Math.min(total, de + troco) });
process.stdout.write(JSON.stringify({ duracao: total, matrix: { include } }));

#!/usr/bin/env node
'use strict';
/* Escreve out/timeline.json (fases do video) para o Corujinha animado. Uso: node scripts/timeline_json.js data/quiz_016.json */
const fs = require('fs'), path = require('path');
const { construir } = require('../src/engine/timeline');
const video = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const fm = path.join(__dirname, '..', 'data', video.video_id + '.marcas.json');
const tl = construir(video, { marcas: fs.existsSync(fm) ? JSON.parse(fs.readFileSync(fm, 'utf8')) : null });
fs.mkdirSync(path.join(__dirname, '..', 'out'), { recursive: true });
fs.writeFileSync(path.join(__dirname, '..', 'out', 'timeline.json'), JSON.stringify(tl));
console.log('timeline', tl.duracao_ms, 'ms,', tl.fases.length, 'fases');

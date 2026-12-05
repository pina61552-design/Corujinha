'use strict';
/* =====================================================================
   QUIZ FACTORY · timeline.js
   Transforma o JSON de um vídeo numa timeline.json: o que aparece e quando.
   Estrutura (a mesma para os 15 modelos, só mudam os tempos):
     abertura → [leitura → contagem → revelacao] x perguntas → final
   Dois modos:
     "estimado": os tempos da voz são calculados pelo número de palavras
                 (serve para testar e pré-visualizar).
     "audio":    usa os tempos reais do áudio (data/<video_id>.marcas.json),
                 ou seja, o vídeo ajusta-se à voz e nunca ao contrário.
   ===================================================================== */
const fs = require('fs');
const path = require('path');

const ABERTURA_MS = 3000;     // intro: gancho + Corujinha
const FINAL_MS = 7000;        // fecho: Facebook = texto do final + SEGUE o perfil (sem pedir interação); YouTube = subscrever
const PALAVRAS_POR_S = 2.6;   // ritmo da voz a 1.0x (estimativa)
const PAUSA_FRASE_S = 0.22;   // pausa extra ao fim de cada frase

/* Regras de tempo por modelo. Os modelos com mecânica própria (Zoom, Quem
   Sou Eu, Personalidade...) ganham o seu perfil quando o template for feito. */
const PERFIL = {
  default: { leituraMin: 2000, revelacaoMin: 2500, folgaRevelacao: 0 },
  14:      { leituraFixa: 2500, revelacaoMin: 2500, folgaRevelacao: 0 }   // Relâmpago
};
const CATEGORIAS = { short: [50, 60], longo: [300, 600] };

function palavras(t) { return String(t || '').trim().split(/\s+/).filter(Boolean).length; }
function frases(t) { return (String(t || '').match(/[.!?]+(\s|$)/g) || []).length; }
function estimarSegundos(texto, velocidade = 1) {
  if (!texto) return 0;
  return palavras(texto) / (PALAVRAS_POR_S * velocidade) + frases(texto) * PAUSA_FRASE_S;
}
/* o que a voz diz na revelação (derivado do JSON, nunca inventado) */
function textoRevelacao(it, modelo) {
  if (it.narracao_revelacao) return it.narracao_revelacao;
  const extra = '';   // Facebook: a curiosidade aparece só escrita, não é falada
  if (Array.isArray(it.opcoes) && it.opcoes.length && /^[A-D]$/.test(it.correta || '')) {
    const k = 'ABCD'.indexOf(it.correta);
    return `É a ${it.correta}, ${it.opcoes[k]}!`;
  }
  if (it.correta === 'V' || it.correta === 'F') return `É ${it.correta === 'V' ? 'verdadeiro' : 'falso'}! ${extra}`.trim();
  return extra;
}

function construir(v, opts = {}) {
  const modo = opts.marcas ? 'audio' : 'estimado';
  const perfil = PERFIL[v.modelo] || PERFIL.default;
  const vel = v.voz_velocidade || 1;
  const fases = [];
  const avisos = [];
  let t = 0;
  const add = (tipo, dur, extra = {}) => { fases.push({ tipo, ini: Math.round(t), fim: Math.round(t + dur), ...extra }); t += dur; };

  const ABERT = (opts.marcas && opts.marcas.abertura_ms) || ABERTURA_MS;
  const FINAL = (opts.marcas && opts.marcas.final_ms) || FINAL_MS;
  add('abertura', ABERT, { gancho: v.gancho });

  v.conteudo.forEach((it, i) => {
    const m = opts.marcas && opts.marcas.itens && opts.marcas.itens[i];
    const leitura = m ? m.leitura_ms
      : (perfil.leituraFixa || Math.max(perfil.leituraMin, Math.round(estimarSegundos(it.narracao, vel) * 1000)));
    const contagem = Math.round((it.tempo || 5) * 1000);
    const rev = m ? m.revelacao_ms
      : Math.max(perfil.revelacaoMin, Math.round(estimarSegundos(textoRevelacao(it, v.modelo), vel) * 1000) + perfil.folgaRevelacao);
    add('leitura', leitura, m && m.opcoes_ms ? { item: i, opcoes_ms: m.opcoes_ms } : { item: i });
    add('contagem', contagem, { item: i, segundos: it.tempo || 5 });
    add('revelacao', rev, { item: i });
  });

  add('final', FINAL);

  const duracao_ms = Math.round(t);
  const [min, max] = v.duracao_livre ? [50, 90] : (CATEGORIAS[v.categoria] || [0, 1e9]);
  const seg = duracao_ms / 1000;
  if (seg < min) {
    const porPergunta = (duracao_ms - ABERT - FINAL) / v.conteudo.length / 1000;
    const precisas = Math.ceil((v.duracao_alvo_s - (ABERT + FINAL) / 1000) / porPergunta);
    avisos.push(`Duração ${seg.toFixed(0)} s: curta para um ${v.categoria} (mínimo ${min} s). ` +
      `Cada pergunta ocupa cerca de ${porPergunta.toFixed(0)} s; para ${v.duracao_alvo_s} s precisas de cerca de ${precisas} perguntas (tens ${v.conteudo.length}).`);
  } else if (seg > max) {
    avisos.push(`Duração ${seg.toFixed(0)} s: longa demais para um ${v.categoria} (máximo ${max} s). Encurta as perguntas e as opções (a voz lê tudo o que está na narração).`);
  }

  return {
    video_id: v.video_id, modelo: v.modelo, tipo: v.tipo, formato: v.formato, modo,
    fps_saida: 30, duracao_ms, total_perguntas: v.conteudo.length, fases, avisos
  };
}

/* ---- linha de comandos: node src/engine/timeline.js data/x.json ---- */
if (require.main === module) {
  const f = process.argv[2];
  if (!f) { console.error('Uso: node src/engine/timeline.js data/<video>.json'); process.exit(2); }
  const v = JSON.parse(fs.readFileSync(f, 'utf8'));
  const tl = construir(v);
  console.log(`${tl.video_id}: ${(tl.duracao_ms / 1000).toFixed(1)} s, ${tl.fases.length} fases (${tl.modo})`);
  tl.avisos.forEach((a) => console.log('aviso: ' + a));
}
module.exports = { construir, estimarSegundos, textoRevelacao, ABERTURA_MS, FINAL_MS };

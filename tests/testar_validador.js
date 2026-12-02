'use strict';
// Cada caso estraga um vídeo válido de propósito; o validador TEM de dar erro.
const fs = require('fs'), path = require('path');
const { validar } = require('../src/engine/validator');
const ler = (n) => JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', n), 'utf8'));
const clone = (o) => JSON.parse(JSON.stringify(o));

const casos = [
  ['modelo 16 é rejeitado',            'multipla_exemplo.json',   (v) => { v.modelo = 16; }],
  ['tipo não bate com o modelo',       'multipla_exemplo.json',   (v) => { v.tipo = 'zoom'; }],
  ['musica_db diferente de -18',       'multipla_exemplo.json',   (v) => { v.musica_db = -10; }],
  ['língua pt-BR',                     'multipla_exemplo.json',   (v) => { v.lingua = 'pt-BR'; }],
  ['conteúdo vazio',                   'multipla_exemplo.json',   (v) => { v.conteudo = []; v.total_perguntas = 0; }],
  ['falta narração',                   'multipla_exemplo.json',   (v) => { delete v.conteudo[0].narracao; }],
  ['"todas as anteriores"',            'multipla_exemplo.json',   (v) => { v.conteudo[0].opcoes[3] = 'Todas as anteriores'; }],
  ['opção com mais de 3 palavras',     'multipla_exemplo.json',   (v) => { v.conteudo[0].opcoes[0] = 'Uma cidade muito grande'; }],
  ['3 opções em vez de 4',             'multipla_exemplo.json',   (v) => { v.conteudo[0].opcoes.pop(); }],
  ['descrição sem CTA',                'multipla_exemplo.json',   (v) => { v.publicacao.descricao = 'Vê o vídeo.'; }],
  ['short com 3 minutos',              'relampago_exemplo.json',  (v) => { v.duracao_alvo_s = 180; }],
  ['longo com 3 minutos',              'multipla_exemplo.json',   (v) => { v.duracao_alvo_s = 180; }],
  ['V/F desequilibrado',               'verdadeiro_falso_exemplo.json', (v) => { v.conteudo.forEach((c) => (c.correta = 'V')); }],
  ['níveis fora de ordem',             'niveis_exemplo.json',     (v) => { v.conteudo[0].nivel = 3; }],
  ['temático com 4 perguntas',         'tematico_exemplo.json',   (v) => { v.conteudo.pop(); v.total_perguntas = 4; }],
  ['sombra sem PNG',                   'sombra_exemplo.json',     (v) => { v.conteudo[0].imagem_sombra = 'a.jpg'; }],
  ['resposta não bate com a opção',    'sombra_exemplo.json',     (v) => { v.conteudo[0].correta = 'B'; }],
  ['zoom no centro',                   'zoom_exemplo.json',       (v) => { v.conteudo[0].foco = { x: 0.5, y: 0.5 }; }],
  ['zoom com valores errados',         'zoom_exemplo.json',       (v) => { v.conteudo[0].zoom = [2, 1, 1]; }],
  ['5 emojis',                         'emojis_exemplo.json',     (v) => { v.conteudo[0].emojis = ['🦁','👑','🐘','🐯','🐒']; }],
  ['blur errado',                      'logotipo_exemplo.json',   (v) => { v.conteudo[0].blur = [10, 5, 0]; }],
  ['erro no centro da imagem',         'ache_o_erro_exemplo.json',(v) => { v.conteudo[0].erro = { x: 0.5, y: 0.5, r: 0.1 }; }],
  ['palavra com 1ª letra escondida',   'complete_a_palavra_exemplo.json', (v) => { v.conteudo[0].ocultas = [0, 3, 5, 6]; }],
  ['palavra com letras a mais escondidas', 'complete_a_palavra_exemplo.json', (v) => { v.conteudo[0].ocultas = [1, 2, 3, 4, 5]; }],
  ['personalidade com resposta certa', 'personalidade_exemplo.json', (v) => { v.conteudo[0].correta = 'A'; }],
  ['personalidade com 2 perfis',       'personalidade_exemplo.json', (v) => { v.perfis.pop(); }],
  ['quem sou eu com 2 pistas',         'quem_sou_eu_exemplo.json', (v) => { v.conteudo[0].pistas.pop(); }],
  ['pista com o nome da resposta',     'quem_sou_eu_exemplo.json', (v) => { v.conteudo[0].pistas[0] = 'Sou um elefante.'; }],
  ['relâmpago com 5 segundos',         'relampago_exemplo.json',  (v) => { v.conteudo[0].tempo = 5; }],
  ['relâmpago com 9 perguntas',        'relampago_exemplo.json',  (v) => { v.conteudo.pop(); v.total_perguntas = 9; }],
  ['verdade/mentira com frase curta',  'verdade_ou_mentira_exemplo.json', (v) => { v.conteudo[0].afirmacao = 'O mel não estraga.'; }],
  ['verdade/mentira sem facto extra',  'verdade_ou_mentira_exemplo.json', (v) => { delete v.conteudo[0].facto_extra; }],
];

let falhas = 0;
// 1) os originais têm de passar
for (const f of fs.readdirSync(path.join(__dirname, '..', 'data')).filter((x) => x.endsWith('_exemplo.json') && !x.startsWith('video_mestre'))) {
  const r = validar(ler(f));
  if (!r.ok) { falhas++; console.log('❌ original devia passar:', f, r.erros); }
}
// 2) os estragados têm de falhar
for (const [nome, ficheiro, estragar] of casos) {
  const v = clone(ler(ficheiro)); estragar(v);
  const r = validar(v);
  if (r.ok) { falhas++; console.log('❌ NÃO detetou:', nome); } else console.log('✅ detetou:', nome, '→', r.erros[0]);
}
// 3) video_id repetido
const ids = new Set();
validar(ler('multipla_exemplo.json'), { idsUsados: ids });
const dup = validar(ler('multipla_exemplo.json'), { idsUsados: ids });
if (dup.ok) { falhas++; console.log('❌ NÃO detetou video_id repetido'); } else console.log('✅ detetou: video_id repetido');

console.log(falhas === 0 ? '\nTODOS OS TESTES PASSARAM' : `\n${falhas} FALHA(S)`);
process.exit(falhas ? 1 : 0);

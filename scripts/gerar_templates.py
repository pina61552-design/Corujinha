#!/usr/bin/env python3
"""Gera src/templates/<modelo>/index.html para os modelos 2 a 15.
Cada modelo é só um bloco de configuração (o que mostrar). A estrutura, o relógio,
a revelação e a Corujinha vêm de src/engine/comum.js, igual ao Modelo 1.
Uso: python3 scripts/gerar_templates.py"""
import pathlib
raiz = pathlib.Path(__file__).resolve().parent.parent

CABECA = """<!DOCTYPE html>
<html lang="pt-AO"><head><meta charset="UTF-8"><title>Modelo {n} · {nome}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../components/base.css"><link rel="stylesheet" href="../../components/header.css">
<link rel="stylesheet" href="../../components/timer.css"><link rel="stylesheet" href="../../components/options.css">
<link rel="stylesheet" href="../../components/reveal.css"><link rel="stylesheet" href="../../components/progress.css">
<link rel="stylesheet" href="../../components/cenas.css"><link rel="stylesheet" href="../../components/modelos.css">
</head><body>
<!--CORUJINHA_SPRITE-->
<div class="stage" id="stage" data-formato="16x9"></div>
<script src="../../engine/comum.js"></script>
<script>
/* Modelo {n} · {nome}. Só diz O QUE mostrar; o resto vem do comum.js */
{corpo}
</script>
<script src="../../engine/player.js" defer></script>
</body></html>
"""

REV_ABCD = "const revABCD = (it, k) => '<b>Resposta certa: ' + it.correta + ' — ' + it.opcoes[k] + '.</b> ' + (it.explicacao || '');\nconst idx = (it) => 'ABCD'.indexOf(it.correta);\nconst ABC = { tipo: 'tres', textos: (it) => it.opcoes, correta: idx };\n"

M = {}

M[2] = ("verdadeiro-falso", "Verdadeiro ou Falso", """
const vf = (it) => (it.correta === 'V' ? 0 : 1);
QF.criar({
  item: 'Afirmação', texto: (it) => it.afirmacao,
  opcoes: { tipo: 'vf', textos: () => ['VERDADEIRO', 'FALSO'], correta: vf },
  iconeInstrucao: '?',
  instrucao: (it, t) => 'Isto é <b>verdadeiro</b> ou <b>falso</b>? Tens <b>' + t + ' segundos</b>!',
  revelacao: (it, k) => '<b>É ' + (k === 0 ? 'VERDADEIRO' : 'FALSO') + '!</b> ' + (it.explicacao || '')
});""")

M[3] = ("niveis", "Níveis de dificuldade", REV_ABCD + """
const COR = ['#22C55E', '#FACC15', '#F97316', '#EF4444', '#A855F7'];
QF.criar({
  prog: 'niveis', opcoes: ABC,
  contador: (i, n) => 'Nível <b>' + (i + 1) + '</b>/' + n,
  rotuloProg: (i, n) => 'Nível <b>' + (i + 1) + '</b>/' + n,
  selo: (it) => '<span class="nivel-selo" style="--nv:' + COR[it.nivel - 1] + '">NÍVEL ' + it.nivel + ' · ' + String(it.nome_nivel).toUpperCase() + '</span>',
  revelacao: revABCD
});""")

M[4] = ("tematico", "Quiz temático", REV_ABCD + """
const comTema = !!VIDEO.imagem_tema;
QF.criar({
  classe: 'tematico', opcoes: ABC, revelacao: revABCD,
  midia: comTema ? (it, i, c) => c.caixa(c.box, VIDEO.imagem_tema, '', '') : null,
  classeMidia: 'quente'
});""")

M[5] = ("sombra", "Sombra", REV_ABCD + """
QF.criar({
  opcoes: ABC, revelacao: revABCD, classeMidia: 'quente recorta',
  midia: (it, i, c) => c.caixa(c.box, it.imagem_sombra, '', '<img class="im-real" src="' + c.url(it.imagem_real) + '" alt="">', 'im-sombra') + '<div class="sombra-tag" id="stag">SOMBRA</div>',
  aoFase: (f, local, it, c) => {
    const fb = document.querySelector('.fitbox'), r = f.tipo === 'revelacao', tag = document.getElementById('stag');
    if (tag) { tag.textContent = r ? 'É ESTE!' : 'SOMBRA'; tag.classList.toggle('rev', r); }
    if (!fb) return;
    fb.classList.toggle('rev', r); if (r) window.since(fb, f.ini);
  }
});""")

M[6] = ("zoom", "Zoom (e borrado)", REV_ABCD + """
const comOp = !!(VIDEO.conteudo[0] && VIDEO.conteudo[0].opcoes);
const zoomHTML = (it, i, c) => {
  const html = c.caixa(c.box, it.imagem, 'zoom-0', '', '');
  return comOp ? html + '<div class="zoom-ponto">🔍 zoom</div>'
    : '<div class="unica">' + html + '<div class="resp-big">' + c.esc(it.resposta) + '</div></div>';
};
QF.criar({
  texto: (it) => it.pergunta || 'O QUE É ISTO?',
  opcoes: comOp ? ABC : { tipo: 'none' },
  midia: comOp ? zoomHTML : null, grande: comOp ? null : zoomHTML, classeMidia: 'recorta',
  instrucao: (it, t) => 'Olha bem para o detalhe. Vou abrir um pouco mais. Tens <b>' + t + ' segundos</b>!',
  revelacao: (it, k) => comOp ? revABCD(it, k) : '<b>É: ' + it.resposta + '!</b> ' + (it.explicacao || ''),
  aoMontar: (it) => { const fb = document.querySelector('.fitbox'); if (fb) fb.style.transformOrigin = (it.foco.x * 100) + '% ' + (it.foco.y * 100) + '%'; },
  aoFase: (f, local, it, c) => {
    const fb = document.querySelector('.fitbox'); if (!fb) return;
    if (f.tipo === 'leitura') { fb.classList.add('zoom-0'); fb.classList.remove('zoom-1'); }
    else { fb.classList.remove('zoom-0'); fb.classList.add('zoom-1'); fb.style.setProperty('--dur', (it.tempo || 8) + 's'); window.since(fb, c.cont.ini); }
  }
});""")

M[7] = ("bandeiras", "Bandeiras", """
QF.criar({
  texto: () => 'De que país é esta bandeira?', opcoes: ABC0(), classeMidia: 'recorta',
  midia: (it, i, c) => c.caixa(c.box, it.imagem, '', '', 'flag-anim'),
  instrucao: (it, t) => 'Que país é este? Escolhe <b>A</b>, <b>B</b> ou <b>C</b>. Tens <b>' + t + ' segundos</b>!',
  revelacao: (it, k) => '<b>Resposta certa: ' + it.correta + ' — ' + it.pais + '.</b> Capital: ' + it.capital + '. ' + it.curiosidade,
  aoFase: (f, local, it, c) => {
    const im = document.querySelector('.flag-anim'); if (!im) return;
    if (f.tipo === 'leitura') { im.style.animation = 'none'; im.style.transform = 'scale(1)'; }
    else { im.style.animation = ''; im.style.transform = ''; im.style.setProperty('--dur', (it.tempo || 8) + 's'); window.since(im, c.cont.ini); }
  }
});
function ABC0() { return { tipo: 'tres', textos: (it) => it.opcoes, correta: (it) => 'ABCD'.indexOf(it.correta) }; }""")

M[8] = ("emojis", "Emojis", REV_ABCD + """
const PERG = { 'Filmes': 'Que filme é este?', 'Países': 'Que país é este?', 'Música': 'Que música é esta?', 'Personagens': 'Que personagem é esta?', 'Comida': 'Que comida é esta?' };
QF.criar({
  texto: (it) => PERG[it.categoria] || 'Adivinha pelos emojis!', opcoes: ABC, revelacao: revABCD, classeMidia: 'recorta',
  midia: (it, i, c) => '<div class="cat-pill">' + c.esc(it.categoria) + '</div><div class="emojis">' + it.emojis.map((e, k) => '<span style="--k:' + k + '">' + e + '</span>').join('') + '</div>',
  instrucao: (it, t) => 'Olha para os emojis e escolhe <b>A</b>, <b>B</b> ou <b>C</b>. Tens <b>' + t + ' segundos</b>!'
});""")

M[9] = ("logotipo-personagem", "Logotipo e personagem", REV_ABCD + """
QF.criar({
  texto: () => 'Que marca ou personagem é esta?', opcoes: ABC, revelacao: revABCD, classeMidia: 'branco recorta',
  midia: (it, i, c) => c.caixa(c.box, it.imagem, '', '', 'logo-fixo'),
  instrucao: (it, t) => 'A imagem vai ficando mais nítida. Tens <b>' + t + ' segundos</b>!',
  aoFase: (f, local, it, c) => {
    const im = document.querySelector('.fitbox img'); if (!im) return;
    if (f.tipo === 'leitura') { im.className = 'logo-fixo'; }
    else { im.className = 'logo-blur'; im.style.setProperty('--dur', (it.tempo || 8) + 's'); window.since(im, c.cont.ini); }
  }
});""")

M[10] = ("ache-o-erro", "Ache o erro", """
const alvo = (e) => '<div class="alvo" style="left:' + (e.x * 100) + '%;top:' + (e.y * 100) + '%;width:' + (e.r * 200) + '%;aspect-ratio:1"></div>';
QF.criar({
  item: 'Imagem', texto: (it) => it.pergunta || 'ACHE O ERRO NESTA IMAGEM!', opcoes: { tipo: 'none' },
  instrucao: (it, t) => 'Procura o que está errado. Tens <b>' + t + ' segundos</b>!',
  revelacao: (it) => '<b>O erro:</b> ' + it.descricao_erro,
  grande: (it, i, c) => {
    const W = c.box.offsetWidth, H = c.box.offsetHeight;
    if (it.variante === 'B') {
      const m = { offsetWidth: (W - 18) / 2, offsetHeight: H };
      return '<div class="dupla"><div class="cx">' + c.caixa(m, it.imagem, '', alvo(it.erro)) + '<div class="etiqueta-ab">A</div></div>' +
        '<div class="cx">' + c.caixa(m, it.imagem_b, '', alvo(it.erro)) + '<div class="etiqueta-ab">B</div></div></div>';
    }
    return '<div class="unica">' + c.caixa(c.box, it.imagem, '', alvo(it.erro)) + '</div>';
  }
});""")

M[11] = ("complete-a-palavra", "Complete a palavra", """
QF.criar({
  item: 'Palavra', texto: () => 'COMPLETA A PALAVRA', opcoes: { tipo: 'none' },
  instrucao: (it, t) => 'Descobre as letras que faltam. Tens <b>' + t + ' segundos</b>!',
  revelacao: (it) => '<b>A palavra é ' + it.palavra.toUpperCase() + '!</b> ' + it.pista,
  grande: (it, i, c) => {
    const letras = [...it.palavra.toUpperCase()];
    return '<div class="palavra-wrap"><div class="cat-pill">' + c.esc(it.categoria) + '</div><div class="tiles">' +
      letras.map((ch, k) => '<div class="tile' + (it.ocultas.includes(k) ? ' oculta' : '') + '" style="--k:' + k + '"><span class="q">?</span><span class="ch">' + ch + '</span></div>').join('') +
      '</div><div class="pista-linha vidro"><i>💡</i><b>' + c.esc(it.pista) + '</b></div></div>';
  },
  aoFase: (f) => document.querySelectorAll('.tile.oculta').forEach((t) => { t.classList.toggle('rev', f.tipo === 'revelacao'); if (f.tipo === 'revelacao') window.since(t, f.ini); })
});""")

M[12] = ("personalidade", "Personalidade", """
const PF = ['perfil-a', 'perfil-b', 'perfil-c'];
QF.criar({
  opcoes: { tipo: 'tres', textos: (it) => it.opcoes, correta: () => -1 },
  etiquetaOpcao: (it, k) => '<div class="ptag">' + VIDEO.perfis[k].nome + '</div>',
  instrucao: (it, t) => 'Escolhe <b>A</b>, <b>B</b> ou <b>C</b>. Não há resposta certa! Tens <b>' + t + ' segundos</b>.',
  revelacao: () => '<b>' + VIDEO.perfis.map((p, k) => 'ABC'[k] + ' = ' + p.nome).join(' · ') + '</b>',
  aoFase: () => document.querySelectorAll('.opcao').forEach((o, k) => o.classList.add(PF[k]))
});""")

M[13] = ("quem-sou-eu", "Quem sou eu?", """
QF.criar({
  texto: () => 'QUEM SOU EU?', opcoes: { tipo: 'none' },
  instrucao: (it, t) => 'Lê as 3 pistas. Quem sou eu? Tens <b>' + t + ' segundos</b>!',
  revelacao: (it) => '<b>Eu sou: ' + it.resposta + '!</b>',
  grande: (it, i, c) => '<div class="pistas" style="padding-bottom:70px">' +
    it.pistas.map((p, k) => '<div class="pista-card vidro"><div class="num">' + (k + 1) + '</div><div class="texto">' + c.esc(p) + '</div></div>').join('') +
    '</div><div class="resp-big">' + c.esc(it.resposta) + '</div>',
  aoFase: (f, local, it, c) => {
    const pal = it.narracao.split(/\\s+/), idx = [];
    pal.forEach((p, k) => { if (/^pista$/i.test(p)) idx.push(k); });
    const dur = c.leitura.fim - c.leitura.ini;
    document.querySelectorAll('.pista-card').forEach((card, k) => window.since(card, c.leitura.ini + (idx[k] !== undefined ? dur * idx[k] / pal.length : dur * k / 3)));
  }
});""")

M[14] = ("relampago", "Relâmpago", REV_ABCD + """
QF.criar({
  item: 'Relâmpago', soBarra: true, opcoes: { tipo: 'duo', textos: (it) => it.opcoes, correta: idx },
  instrucao: (it, t) => 'Rápido! Só tens <b>' + t + ' segundos</b>!',
  revelacao: revABCD
});""")

M[15] = ("verdade-ou-mentira", "Verdade ou mentira", """
const vm = (it) => (it.correta === 'V' ? 0 : 1);
QF.criar({
  item: 'Afirmação', texto: (it) => it.afirmacao, classeMidia: 'recorta',
  opcoes: { tipo: 'vf', textos: () => ['VERDADE', 'MENTIRA'], correta: vm },
  midia: (it, i, c) => c.caixa(c.box, it.imagem, '', ''),
  instrucao: (it, t) => 'Isto é <b>verdade</b> ou <b>mentira</b>? Tens <b>' + t + ' segundos</b>!',
  revelacao: (it, k) => '<b>É ' + (k === 0 ? 'VERDADE' : 'MENTIRA') + '!</b> ' + it.facto_extra
});""")

for n, (pasta, nome, corpo) in M.items():
    d = raiz / 'src' / 'templates' / pasta
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(CABECA.replace('{n}', str(n)).replace('{nome}', nome).replace('{corpo}', corpo.strip('\n')), encoding='utf-8')
    print('✔', pasta)

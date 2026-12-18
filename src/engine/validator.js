'use strict';
/* =====================================================================
   QUIZ FACTORY · validator.js
   Valida o JSON de um vídeo antes de qualquer renderização.
   Regra de ouro: se houver 1 erro, o motor PARA. Avisos não param.

   Uso (linha de comandos):
     node src/engine/validator.js data/multipla_exemplo.json
     node src/engine/validator.js --todos            (valida a pasta data/)
   Uso (código):
     const { validar } = require('./validator');
     const r = validar(json);   // { ok, erros:[], avisos:[] }
   ===================================================================== */
const fs = require('fs');
const path = require('path');

/* ---------- Tabelas fixas ---------- */
const MODELOS = {
  1: 'multipla', 2: 'verdadeiro-falso', 3: 'niveis', 4: 'tematico', 5: 'sombra',
  6: 'zoom', 7: 'bandeiras', 8: 'emojis', 9: 'logotipo-personagem', 10: 'ache-o-erro',
  11: 'complete-a-palavra', 12: 'personalidade', 13: 'quem-sou-eu', 14: 'relampago',
  15: 'verdade-ou-mentira'
};
const MUSICAS = ['curiosidade-leve', 'tensao', 'rapida-120bpm', 'misterio', 'leve-divertida'];
const MUSICA_POR_MODELO = {
  1: 'curiosidade-leve', 4: 'curiosidade-leve', 7: 'curiosidade-leve', 15: 'curiosidade-leve',
  3: 'tensao', 10: 'tensao', 13: 'tensao',
  14: 'rapida-120bpm',
  5: 'misterio', 6: 'misterio', 9: 'misterio',
  8: 'leve-divertida', 11: 'leve-divertida', 12: 'leve-divertida'
};
const LETRAS = ['A', 'B', 'C', 'D'];   // 3 opções (Facebook) ou 4 (longo); a contagem é validada por opcoes()
const TEMPO_FB = 5;               // relógio fixo: 5 s
const PERGUNTAS_FB = 4;           // perfil (1 minuto): 4 perguntas
const PERGUNTAS_SHORT_LIVRE = 6;  // Shorts do YouTube e videos curtos da Pagina: 6 perguntas
const PERGUNTAS_SHORT_LIVRE_OK = [6, 10];  // 6 (Pagina/YouTube/Instagram) ou 10 (TikTok e Instagram)

/* ---------- Utilitários ---------- */
const txt = (s) => typeof s === 'string' && s.trim().length > 0;
const palavras = (s) => (txt(s) ? s.trim().split(/\s+/).length : 0);
const norm = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
const num = (n) => typeof n === 'number' && Number.isFinite(n);
const ehPNG = (s) => txt(s) && /\.png$/i.test(s);

/* ---------- Verificações comuns a um item (pergunta) ---------- */
function opcoes(it, n, p, err) {
  if (!Array.isArray(it.opcoes) || it.opcoes.length !== n) {
    err(`${p} precisa de exatamente ${n} opções (tem ${Array.isArray(it.opcoes) ? it.opcoes.length : 0}).`);
    return false;
  }
  if (it.opcoes.some((o) => !txt(o))) { err(`${p} tem uma opção vazia.`); return false; }
  const vistas = new Set(it.opcoes.map(norm));
  if (vistas.size !== it.opcoes.length) err(`${p} tem opções repetidas.`);
  const validas = LETRAS.slice(0, n);
  if (!validas.includes(it.correta)) {
    err(`${p} "correta" tem de ser ${validas.join(', ')} (veio ${JSON.stringify(it.correta)}).`);
    return false;
  }
  return true;
}
function verdadeiroFalso(lista, err, nome) {
  let v = 0, f = 0;
  lista.forEach((it, i) => {
    if (it.correta === 'V') v++;
    else if (it.correta === 'F') f++;
    else err(`${nome} ${i + 1}: "correta" tem de ser "V" ou "F".`);
  });
  if (lista.length >= 2 && Math.abs(v - f) > 1) {
    err(`Tem de haver 50% verdadeiras e 50% falsas (agora: ${v} V e ${f} F).`);
  }
}
function coerencia(it, campo, p, err) {
  // a opção marcada como correta tem de ser a mesma coisa que a resposta escrita
  if (!Array.isArray(it.opcoes) || !LETRAS.includes(it.correta) || !txt(it[campo])) return;
  const marcada = it.opcoes[LETRAS.indexOf(it.correta)];
  if (norm(marcada) !== norm(it[campo])) {
    err(`${p} a opção ${it.correta} ("${marcada}") não bate com "${campo}" ("${it[campo]}").`);
  }
}
function foraDoCentro(x, y) { return !(Math.abs(x - 0.5) < 0.2 && Math.abs(y - 0.5) < 0.2); }

/* ---------- Regras de cada um dos 15 modelos ---------- */
const REGRAS = {
  1(it, p, v, err) { // múltipla
    if (!txt(it.pergunta)) return err(`${p} falta "pergunta".`);
    if (palavras(it.pergunta) > 12) err(`${p} a pergunta tem ${palavras(it.pergunta)} palavras (máximo 12).`);
    if (!opcoes(it, v.categoria === 'longo' ? 4 : 3, p, err)) return;   // longo (YouTube/Página): 4 opções
    if (txt(it.imagem_prompt) || txt(it.imagem)) {   // imagem opcional: nunca pode dar a resposta
      const pr = norm(it.imagem_prompt || '').replace(/[^a-z0-9 ]/g, ' ');
      const ops = it.opcoes.map((o) => norm(o).replace(/[^a-z0-9 ]/g, ' ').trim()).filter((o) => o.length > 2);
      ops.forEach((o) => { if ((' ' + pr + ' ').includes(' ' + o + ' ')) err(`${p} o "imagem_prompt" contém a opção "${o}": a imagem não pode dar a resposta.`); });
      if (/\b(answer|correct|label|caption|text)\b/.test(pr) && !/no text/.test(pr)) err(`${p} o "imagem_prompt" não deve pedir texto/legendas na imagem.`);
    }
    it.opcoes.forEach((o) => {
      if (palavras(o) > 3) err(`${p} a opção "${o}" tem mais de 3 palavras.`);
      if (/todas as anteriores|nenhuma das anteriores/i.test(o)) err(`${p} nunca uses "todas as anteriores".`);
    });
  },
  2(it, p, v, err) { // verdadeiro ou falso
    if (!txt(it.afirmacao)) err(`${p} falta "afirmacao".`);
  },
  3(it, p, v, err, av, i) { // níveis
    if (!txt(it.pergunta)) return err(`${p} falta "pergunta".`);
    if (it.nivel !== i + 1) err(`${p} "nivel" tem de ser ${i + 1} (veio ${JSON.stringify(it.nivel)}).`);
    opcoes(it, 3, p, err);
  },
  4(it, p, v, err) { // temático
    if (!txt(it.pergunta)) return err(`${p} falta "pergunta".`);
    opcoes(it, 3, p, err);
  },
  5(it, p, v, err, av) { // sombra
    if (!txt(it.pergunta)) err(`${p} falta "pergunta".`);
    if (!ehPNG(it.imagem_sombra)) err(`${p} "imagem_sombra" tem de ser um PNG (fundo transparente).`);
    if (!ehPNG(it.imagem_real)) err(`${p} "imagem_real" tem de ser um PNG.`);
    if (txt(it.imagem_sombra) && it.imagem_sombra === it.imagem_real) err(`${p} sombra e imagem real são o mesmo ficheiro.`);
    if (opcoes(it, 3, p, err)) coerencia(it, 'resposta', p, err);
    if (!txt(it.resposta)) err(`${p} falta "resposta".`);
  },
  6(it, p, v, err) { // zoom
    if (!txt(it.imagem)) err(`${p} falta "imagem" (alta resolução).`);
    if (!txt(it.resposta)) err(`${p} falta "resposta".`);
    const f = it.foco;
    if (!f || !num(f.x) || !num(f.y) || f.x < 0 || f.x > 1 || f.y < 0 || f.y > 1) {
      err(`${p} "foco" tem de ser {x,y} entre 0 e 1.`);
    } else if (!foraDoCentro(f.x, f.y)) {
      err(`${p} o foco do zoom não pode estar no centro (usa um canto com textura).`);
    }
    if (it.zoom !== undefined) {
      const z = it.zoom;
      if (!Array.isArray(z) || z.length !== 3 || z.some((n) => typeof n !== 'number' || n < 1 || n > 12) || !(z[0] >= z[1] && z[1] >= z[2])) {
        err(`${p} "zoom" tem de ser [inicio, meio, fim] decrescente entre 1 e 12 (ex.: [3, 1.8, 1] ou [8, 5, 2.6]).`);
      }
    }
    if (it.opcoes !== undefined && opcoes(it, 3, p, err)) coerencia(it, 'resposta', p, err);
  },
  7(it, p, v, err) { // bandeiras
    if (!txt(it.imagem)) err(`${p} falta "imagem" (bandeira oficial).`);
    ['pais', 'capital', 'curiosidade'].forEach((c) => { if (!txt(it[c])) err(`${p} falta "${c}".`); });
    if (opcoes(it, 3, p, err)) coerencia(it, 'pais', p, err);
  },
  8(it, p, v, err) { // emojis
    if (!txt(it.categoria)) err(`${p} falta "categoria".`);
    if (!Array.isArray(it.emojis) || it.emojis.length < 1 || it.emojis.length > 3) {
      err(`${p} "emojis" tem de ter entre 1 e 3 emojis.`);
    }
    if (opcoes(it, 3, p, err)) coerencia(it, 'resposta', p, err);
    if (!txt(it.resposta)) err(`${p} falta "resposta".`);
  },
  9(it, p, v, err) { // logotipo e personagem
    if (!txt(it.imagem)) err(`${p} falta "imagem" (logo ou personagem, fundo branco).`);
    if (!txt(it.resposta)) err(`${p} falta "resposta".`);
    if (opcoes(it, 3, p, err)) coerencia(it, 'resposta', p, err);
    if (it.blur !== undefined) {
      const b = it.blur;
      if (!Array.isArray(b) || b.length !== 3 || b[0] !== 18 || b[1] !== 8 || b[2] !== 0) {
        err(`${p} "blur" tem de ser [18, 8, 0].`);
      }
    }
  },
  10(it, p, v, err) { // ache o erro
    if (!txt(it.imagem)) err(`${p} falta "imagem".`);
    if (!txt(it.descricao_erro)) err(`${p} falta "descricao_erro" (o que está errado).`);
    const e = it.erro;
    if (!e || !num(e.x) || !num(e.y) || !num(e.r) || e.x < 0 || e.x > 1 || e.y < 0 || e.y > 1 || e.r <= 0) {
      err(`${p} "erro" tem de ser {x,y,r} (x e y entre 0 e 1, r > 0).`);
    } else if (!foraDoCentro(e.x, e.y)) {
      err(`${p} o erro não pode estar no centro da imagem.`);
    }
    if (it.variante !== undefined && !['A', 'B'].includes(it.variante)) err(`${p} "variante" é "A" ou "B".`);
    if (it.variante === 'B' && !txt(it.imagem_b)) err(`${p} a variante B precisa de "imagem_b".`);
  },
  11(it, p, v, err) { // complete a palavra
    if (!txt(it.categoria)) err(`${p} falta "categoria".`);
    if (!txt(it.pista)) err(`${p} falta "pista".`);
    if (!txt(it.palavra) || !/^[A-Za-zÀ-ÿ]+$/.test(it.palavra)) return err(`${p} "palavra" tem de ser só letras.`);
    const n = [...it.palavra].length;
    if (n < 5 || n > 10) err(`${p} a palavra tem ${n} letras (tem de ter 5 a 10).`);
    if (!Array.isArray(it.ocultas) || it.ocultas.length === 0) return err(`${p} falta "ocultas" (posições escondidas).`);
    if (new Set(it.ocultas).size !== it.ocultas.length) err(`${p} "ocultas" tem posições repetidas.`);
    if (it.ocultas.some((k) => !Number.isInteger(k) || k < 0 || k >= n)) err(`${p} "ocultas" tem posições fora da palavra.`);
    if (it.ocultas.includes(0) || it.ocultas.includes(n - 1)) err(`${p} nunca escondas a primeira nem a última letra.`);
    const min = Math.ceil(n * 0.4), max = Math.floor(n * 0.5);
    if (it.ocultas.length < min || it.ocultas.length > max) {
      err(`${p} tens de esconder entre ${min} e ${max} letras (escondeste ${it.ocultas.length}).`);
    }
  },
  12(it, p, v, err) { // personalidade
    if (!txt(it.pergunta)) return err(`${p} falta "pergunta".`);
    if ('correta' in it) err(`${p} a personalidade não tem resposta certa (tira "correta").`);
    if (!Array.isArray(it.opcoes) || it.opcoes.length !== 3 || it.opcoes.some((o) => !txt(o))) {
      err(`${p} precisa de exatamente 3 opções (A, B, C), uma por perfil.`);
    }
  },
  13(it, p, v, err) { // quem sou eu
    if (!txt(it.resposta)) err(`${p} falta "resposta".`);
    const maxP = it.opcoes !== undefined ? 1 : 3;   // com opções: 1 pista (frase única) + A, B, C
    if (!Array.isArray(it.pistas) || it.pistas.length < maxP || it.pistas.length > 3 || it.pistas.some((s) => !txt(s))) {
      return err(`${p} precisa de ${it.opcoes !== undefined ? 'pelo menos 1 pista (até 3)' : 'exatamente 3 pistas (vaga, média, óbvia)'}.`);
    }
    const r = norm(it.resposta);
    it.pistas.forEach((s, k) => {
      if (r && norm(s).includes(r)) err(`${p} a pista ${k + 1} contém a resposta ("${it.resposta}").`);
      if ((s.match(/[.!?]/g) || []).length > 1) err(`${p} a pista ${k + 1} tem de ser 1 frase só.`);
    });
    if (it.opcoes !== undefined && opcoes(it, 3, p, err)) coerencia(it, 'resposta', p, err);
  },
  14(it, p, v, err, av) { // relâmpago
    if (!txt(it.pergunta)) return err(`${p} falta "pergunta".`);
    if (palavras(it.pergunta) > 10) err(`${p} a pergunta é longa demais para 1 segundo (${palavras(it.pergunta)} palavras, máximo 10).`);
        opcoes(it, 2, p, err);
  },
  15(it, p, v, err) { // verdade ou mentira
    const n = palavras(it.afirmacao);
    if (n < 8 || n > 12) err(`${p} a afirmação tem ${n} palavras (tem de ter 8 a 12).`);
    if (!txt(it.facto_extra)) err(`${p} falta "facto_extra" (o facto para contar a alguém).`);
    if (!txt(it.imagem)) err(`${p} falta "imagem" (ajuda, mas não revela).`);
  }
};
const NOME_ITEM = {
  1: 'Pergunta', 2: 'Afirmação', 3: 'Pergunta', 4: 'Pergunta', 5: 'Pergunta', 6: 'Pergunta', 7: 'Pergunta',
  8: 'Pergunta', 9: 'Pergunta', 10: 'Imagem', 11: 'Palavra', 12: 'Pergunta', 13: 'Pergunta', 14: 'Pergunta',
  15: 'Afirmação'
};

/* ---------- Validação principal ---------- */
function validar(v, ctx = {}) {
  const erros = [], avisos = [];
  const err = (m) => erros.push(m);
  const av = (m) => avisos.push(m);

  if (!v || typeof v !== 'object' || Array.isArray(v)) {
    return { ok: false, erros: ['O JSON tem de ser um objeto.'], avisos };
  }

  // identificação
  if (!txt(v.video_id) || !/^quiz_\d{3,}$/.test(v.video_id)) err('"video_id" tem de ser tipo quiz_001.');
  if (ctx.idsUsados && txt(v.video_id)) {
    if (ctx.idsUsados.has(v.video_id)) err(`"video_id" ${v.video_id} já foi usado noutro vídeo.`);
    ctx.idsUsados.add(v.video_id);
  }
  if (!Number.isInteger(v.modelo) || v.modelo < 1 || v.modelo > 15) {
    err(`"modelo" tem de ser um número de 1 a 15 (veio ${JSON.stringify(v.modelo)}).`);
  } else if (v.tipo !== MODELOS[v.modelo]) {
    err(`"tipo" tem de ser "${MODELOS[v.modelo]}" para o modelo ${v.modelo} (veio ${JSON.stringify(v.tipo)}).`);
  }
  if (!txt(v.titulo)) err('Falta "titulo".');
  if (!txt(v.tema)) err('Falta "tema".');

  // formato e duração
  const formatos = ['16:9', '9:16'];
  if (!Array.isArray(v.formato) || v.formato.length === 0 || v.formato.some((f) => !formatos.includes(f))) {
    err('"formato" tem de ser uma lista com "16:9" e/ou "9:16".');
  }
  if (!['short', 'longo'].includes(v.categoria)) {
    err('"categoria" tem de ser "short" ou "longo".');
  } else if (!num(v.duracao_alvo_s)) {
    err('Falta "duracao_alvo_s" (em segundos).');
  } else if (v.categoria === 'short') {
    if (v.duracao_livre) { if (v.duracao_alvo_s < 50 || v.duracao_alvo_s > 200) err(`Um short livre (Página/YouTube/Instagram/TikTok) dura de 50 a 200 s; veio ${v.duracao_alvo_s} s.`); }
    else if (v.duracao_alvo_s < 50 || v.duracao_alvo_s > 60) err(`Um short dura cerca de 1 minuto (50 a 60 s); veio ${v.duracao_alvo_s} s.`);
  } else {
    if (v.duracao_alvo_s < 180 || v.duracao_alvo_s > 600) err(`Um vídeo longo dura de 3 a 10 minutos (180 a 600 s); veio ${v.duracao_alvo_s} s.`);
  }

  // língua, voz, música, gancho
  if (v.lingua !== 'pt-AO') err('"lingua" tem de ser sempre "pt-AO".');
  if (!txt(v.voz)) err('Falta "voz".');
  if (!MUSICAS.includes(v.musica)) err(`"musica" tem de ser uma de: ${MUSICAS.join(', ')}.`);
  else if (MUSICA_POR_MODELO[v.modelo] && v.musica !== MUSICA_POR_MODELO[v.modelo]) {
    av(`O modelo ${v.modelo} costuma usar a música "${MUSICA_POR_MODELO[v.modelo]}" (usaste "${v.musica}").`);
  }
  if (v.musica_db !== -18) err('"musica_db" tem de ser sempre -18.');
  if (![1, 2, 3, 4, 5].includes(v.gancho)) err('"gancho" tem de ser 1, 2, 3, 4 ou 5 (os 5 ganchos do canal).');

  // conteúdo
  if (!Array.isArray(v.conteudo) || v.conteudo.length === 0) {
    err('"conteudo" está vazio ou não é uma lista.');
  } else {
    if (v.total_perguntas !== v.conteudo.length) {
      err(`"total_perguntas" (${v.total_perguntas}) não bate com o conteúdo (${v.conteudo.length}).`);
    }
    const m = v.modelo;
    if (v.categoria === 'short' && !v.duracao_livre && v.conteudo.length !== PERGUNTAS_FB) err(`Um vídeo do perfil tem exatamente ${PERGUNTAS_FB} perguntas (tem ${v.conteudo.length}).`);
    if (v.categoria === 'short' && v.duracao_livre && !PERGUNTAS_SHORT_LIVRE_OK.includes(v.conteudo.length)) err(`Um short livre tem 6 ou 10 perguntas (tem ${v.conteudo.length}).`);
    if (v.categoria === 'longo' && (v.conteudo.length < 8 || v.conteudo.length > 20)) err(`Um vídeo longo tem de 8 a 20 perguntas (tem ${v.conteudo.length}).`);
    if (m === 3 && v.categoria !== 'short' && v.conteudo.length !== 5) err('Os Níveis têm exatamente 5 perguntas (Fácil a Impossível).');
    if (m === 4 && v.categoria !== 'short' && v.conteudo.length !== 5) err('O Temático tem exatamente 5 perguntas do mesmo tema.');
    if (m === 12 && v.conteudo.length !== PERGUNTAS_FB) err('A Personalidade tem exatamente 4 perguntas.');
    

    if (REGRAS[m]) {
      v.conteudo.forEach((it, i) => {
        const p = `${NOME_ITEM[m]} ${i + 1}:`;
        if (!it || typeof it !== 'object') return err(`${p} não é um objeto.`);
        if (!txt(it.narracao)) err(`${p} falta "narracao" (a voz só lê o que está aqui).`);
        const TEMPO_V = v.categoria === 'longo' ? 10 : TEMPO_FB;   // longo: relógio de 10 s
        if (it.tempo !== TEMPO_V) err(`${p} "tempo" tem de ser ${TEMPO_V} (o relógio conta ${TEMPO_V} s neste tipo de vídeo).`);
        if (it.explicacao !== undefined && !txt(it.explicacao)) err(`${p} "explicacao" está vazia (tira o campo ou escreve a curiosidade).`);
        REGRAS[m](it, p, v, err, av, i);
      });
      if (m === 2 || m === 15) verdadeiroFalso(v.conteudo, err, NOME_ITEM[m]);
    }

    // regras ao nível do vídeo
    if (m === 12) {
      const perfis = v.perfis;
      if (!Array.isArray(perfis) || perfis.length !== 3) err('A Personalidade precisa de exatamente 3 "perfis".');
      else perfis.forEach((pf, k) => {
        if (!pf || !txt(pf.nome) || !txt(pf.descricao)) err(`Perfil ${k + 1}: precisa de "nome" e "descricao".`);
      });
    }
    if (m === 4) {
      // nunca misturar temas: o tema do vídeo é o único
      if (v.conteudo.some((it) => it && it.tema && norm(it.tema) !== norm(v.tema))) {
        err('No Temático todas as perguntas são do MESMO tema (não ponhas "tema" diferente nas perguntas).');
      }
    }
    if (m === 14 && v.voz_velocidade !== undefined && v.voz_velocidade !== 1.2) av('No Relâmpago a voz vai a 1.2x.');
  }

  // capa
  const c = v.capa;
  if (!c || !txt(c.texto)) err('"capa.texto" em falta.');
  else if (palavras(c.texto) > 4) av('O texto da capa deve ser curto (até 4 palavras) para ler no telemóvel.');
  if (!c || !txt(c.imagem)) err('"capa.imagem" em falta.');
  if (!c || !/^#[0-9a-fA-F]{6}$/.test(c.cor || '')) err('"capa.cor" tem de ser uma cor tipo #facc15.');

  // publicação
  const pb = v.publicacao;
  if (!pb || !txt(pb.titulo_youtube)) err('"publicacao.titulo_youtube" em falta.');
  else if (pb.titulo_youtube.length > 100) err('O título do YouTube tem mais de 100 caracteres.');
  if (!pb || !txt(pb.descricao)) err('"publicacao.descricao" em falta.');
  if (!pb || !Array.isArray(pb.hashtags) || pb.hashtags.length === 0) err('"publicacao.hashtags" em falta.');
  else if (pb.hashtags.some((h) => !/^#\S+$/.test(h))) err('Cada hashtag começa com # e não tem espaços.');

  return { ok: erros.length === 0, erros, avisos };
}

/* ---------- Linha de comandos ---------- */
function ficheirosJSON(dir) {
  return fs.readdirSync(dir)
    .filter((f) => f.endsWith('.json') && !f.startsWith('video_mestre'))
    .sort()
    .map((f) => path.join(dir, f));
}
function correr(args) {
  const raiz = path.resolve(__dirname, '..', '..');
  const alvos = args.includes('--todos') || args.length === 0
    ? ficheirosJSON(path.join(raiz, 'data'))
    : args.filter((a) => !a.startsWith('--'));
  const idsUsados = new Set();
  let falhou = 0;
  for (const f of alvos) {
    let r;
    try {
      r = validar(JSON.parse(fs.readFileSync(f, 'utf8')), { idsUsados });
    } catch (e) {
      r = { ok: false, erros: ['JSON inválido: ' + e.message], avisos: [] };
    }
    console.log(`${r.ok ? '✅' : '❌'} ${path.basename(f)}`);
    r.erros.forEach((m) => console.log('   ERRO:  ' + m));
    r.avisos.forEach((m) => console.log('   aviso: ' + m));
    if (!r.ok) falhou++;
  }
  console.log(`\n${alvos.length - falhou}/${alvos.length} vídeos válidos.`);
  return falhou === 0 ? 0 : 1;
}

if (require.main === module) process.exit(correr(process.argv.slice(2)));
module.exports = { validar, MODELOS, MUSICAS, MUSICA_POR_MODELO };

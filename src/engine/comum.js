'use strict';
/* =====================================================================
   QUIZ FACTORY · comum.js  (passo 5)
   Fábrica de templates: cada um dos modelos 2 a 15 só diz O QUE mostra
   (texto, opções, imagem, mecânica própria). Tudo o resto (estrutura do
   ecrã, relógio, destaque das opções, revelação, Corujinha, "Boa!")
   vem daqui, igual ao Modelo 1.
   Usa: window.VIDEO, window.TIMELINE (postos pelo renderizador) e
   window.since (posto pelo player).
   ===================================================================== */
(function () {
  const $ = (id) => document.getElementById(id);
  const L = ['A', 'B', 'C', 'D'];
  const ICON_V = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const ICON_F = '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/></svg>';
  const dim = {};

  const url = (p) => (/^(https?:|data:|\/)/.test(p) ? p : '../../../' + p);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  /* ---- imagens: carrega todas antes do primeiro fotograma ---- */
  function listaImagens() {
    const out = new Set();
    const rec = (o) => {
      if (typeof o === 'string') { if (/\.(png|jpe?g|webp|svg)$/i.test(o)) out.add(o); }
      else if (Array.isArray(o)) o.forEach(rec);
      else if (o && typeof o === 'object') Object.values(o).forEach(rec);
    };
    rec(window.VIDEO.conteudo);
    if (window.VIDEO.imagem_tema) out.add(window.VIDEO.imagem_tema);
    return [...out];
  }
  function precarregar() {
    window.__imagensProntas = Promise.all(listaImagens().map((p) => new Promise((res) => {
      const im = new Image();
      im.onload = () => { dim[p] = [im.naturalWidth, im.naturalHeight]; res(); };
      im.onerror = () => { dim[p] = null; res(); };
      im.src = url(p);
    })));
  }
  const falta = (src) => '<div class="img-falta"><b>FALTA IMAGEM</b><span>' + esc(src || '(sem caminho)') + '</span></div>';
  /* caixa com o tamanho exato da imagem, centrada dentro de "box" (para x,y em 0..1 baterem certo) */
  function caixa(box, src, cls, dentro, imgCls) {
    const d = dim[src];
    if (!d) return falta(src);
    const W = box.offsetWidth, H = box.offsetHeight, cobrir = /(^|\s)cobrir(\s|$)/.test(cls || ''), r = (cobrir ? Math.max : Math.min)(W / d[0], H / d[1]), w = d[0] * r, h = d[1] * r;
    return '<div class="fitbox ' + (cls || '') + '" style="left:' + ((W - w) / 2).toFixed(1) + 'px;top:' + ((H - h) / 2).toFixed(1) + 'px;width:' + w.toFixed(1) + 'px;height:' + h.toFixed(1) + 'px">' +
      '<img class="' + (imgCls || '') + '" src="' + url(src) + '" alt="">' + (dentro || '') + '</div>';
  }

  const ESQUELETO =
    '<div class="fundo-vivo"></div><div class="fundo-tema"></div><div class="particulas"></div><div class="vinheta"></div>' +
    '<div class="corujinha-canto" id="coruja" data-estado="n"><img class="cj" src="../../../assets/marca/corujinha3d.png" alt=""></div><div class="boa" id="boa">Boa!</div>' +
    '<div class="layout" id="layout">' +
    '<div class="area-header header-quiz vidro"><span class="canal">Teste o Seu Conhecimento</span><span class="chip-tema" id="chip"></span><span class="contador" id="contador"></span></div>' +
    '<div class="area-pergunta cartao-pergunta vidro" id="cartao"><div class="texto" id="ptexto"></div><div class="selo" id="selo"></div></div>' +
    '<div class="area-lado" id="lado"><div class="midia" id="midia"></div>' +
    '<div class="timer" id="timer"><div class="timer-relogio"><div class="timer-mostrador">' +
    '<svg class="timer-anel" viewBox="0 0 200 200"><circle class="trilho" cx="100" cy="100" r="88"/><circle class="arco" cx="100" cy="100" r="88" pathLength="100"/></svg>' +
    '<span class="timer-num"></span><span class="timer-rotulo">segundos</span></div></div><div class="timer-bar"><div class="timer-fill"></div></div></div></div>' +
    '<div class="area-opcoes opcoes" id="opcoes"></div>' +
    '<div class="area-revelacao"><div class="progresso pontos" id="prog"></div>' +
    '<div class="faixa vidro" id="faixa" style="margin-top:14px"><div class="icone" id="ficone">?</div><div class="texto" id="ftexto"></div></div></div>' +
    '</div>';

  /* posições (em fração da narração) onde começa cada letra: "A," "B,"... */
  function posicoesLetras(narracao, n) {
    const pal = narracao.split(/\s+/);
    return { total: pal.length, pos: L.slice(0, n).map((l) => pal.findIndex((p) => p === l + ',')) };
  }

  function criar(cfg) {
    const V = window.VIDEO, TL = window.TIMELINE;
    if (!V) return;
    precarregar();
    const stage = $('stage');
    stage.innerHTML = ESQUELETO;
    stage.dataset.modelo = V.modelo;
    const temM = (it) => !!cfg.midia && (!cfg.temMidia || !!cfg.temMidia(it));   // cfg.temMidia: imagem opcional por pergunta
    if (cfg.midia && !cfg.temMidia) stage.classList.add('tem-midia');
    if (cfg.classe) stage.classList.add(cfg.classe);
    const opc = cfg.opcoes || { tipo: 'tres' };
    const FASES = TL.fases;
    const ctxBase = { $, L, url, esc, dim, caixa, falta, FASES, V };

    const faseDe = (tipo, item) => FASES.find((x) => x.tipo === tipo && x.item === item);
    const itemTexto = (it) => (cfg.texto ? cfg.texto(it) : it.pergunta);
    const nOpc = () => ({ abcd: 4, tres: 3, duo: 2, vf: 2, none: 0 }[opc.tipo]);

    function htmlOpcoes(it) {
      if (opc.tipo === 'none') return '';
      const txt = opc.textos(it);
      return txt.map((o, k) => {
        const letra = opc.tipo === 'vf' ? (k === 0 ? ICON_V : ICON_F) : L[k];
        return '<div class="opcao pop-entrada" style="--i:' + (k + 1) + '"><div class="letra">' + letra + '</div><div class="texto' + (o.length > 22 && opc.tipo !== 'vf' ? ' sm' : '') + '">' + esc(o) + '</div><div class="marca">✓</div>' + (cfg.etiquetaOpcao ? cfg.etiquetaOpcao(it, k) : '') + '</div>';
      }).join('');
    }

    window.Template = {
      montar(i) {
        const it = V.conteudo[i], n = V.conteudo.length;
        const ctx = Object.assign({ i, it }, ctxBase);
        stage.classList.toggle('revelando', false);
        $('chip').textContent = V.tema;
        $('contador').innerHTML = cfg.contador ? cfg.contador(i, n, it) : ((cfg.item || 'Pergunta') + ' <b>' + (i + 1) + '</b>/' + n);
        const tx = itemTexto(it);
        $('ptexto').textContent = tx;
        $('cartao').classList.toggle('longa', tx.length > 70);
        $('selo').innerHTML = cfg.selo ? cfg.selo(it, i) : '';
        const op = $('opcoes');
        op.className = 'area-opcoes opcoes' + (opc.tipo === 'duo' ? ' duo' : opc.tipo === 'vf' ? ' duo vf' : opc.tipo === 'tres' ? ' tres' : '') + (opc.tipo === 'none' ? ' grande-zona' : '');
        op.innerHTML = htmlOpcoes(it);
        const t = $('timer'); t.className = 'timer' + (cfg.soBarra ? ' so-barra' : '');
        const tempo = it.tempo || 5;
        t.style.cssText = '--total:' + tempo + ';--dur:' + tempo + 's;--seg:' + tempo;
        const mid = $('midia');
        if (cfg.temMidia) stage.classList.toggle('tem-midia', temM(it));
        mid.style.display = temM(it) ? '' : 'none';
        mid.className = 'midia ' + (cfg.classeMidia || '');
        mid.innerHTML = '';
        if (temM(it)) mid.innerHTML = cfg.midia(it, i, Object.assign({ box: mid }, ctx)) || '';
        if (opc.tipo === 'none' && cfg.grande) op.innerHTML = cfg.grande(it, i, Object.assign({ box: op }, ctx)) || '';
        $('prog').className = 'progresso ' + (cfg.prog || 'pontos');
        $('prog').innerHTML = (cfg.rotuloProg ? '<span class="rotulo">' + cfg.rotuloProg(i, n, it) + '</span>' : '<span class="rotulo"></span>') +
          '<div class="trilha">' + Array.from({ length: n }, (_, k) => '<i class="seg ' + (k < i ? 'feito' : k === i ? 'agora' : '') + '"></i>').join('') + '</div>';
        $('coruja').classList.remove('festa'); $('boa').classList.remove('on');
        $('coruja').dataset.estado = 'n';
        $('faixa').className = 'faixa vidro'; $('ficone').textContent = '?';
        if (cfg.aoMontar) cfg.aoMontar(it, i, ctx);
      },

      fase(f, local) {
        const it = V.conteudo[f.item], tm = $('timer'), ops = document.querySelectorAll('.opcao');
        const leitura = faseDe('leitura', f.item), cont = faseDe('contagem', f.item);
        const ctx = Object.assign({ i: f.item, it, leitura, cont, rev: faseDe('revelacao', f.item), local }, ctxBase);
        const tempo = it.tempo || 5;
        if (f.tipo !== 'revelacao') {
          stage.classList.remove('revelando');
          $('faixa').className = 'faixa vidro'; $('ficone').textContent = cfg.iconeInstrucao || '?';
          $('ftexto').innerHTML = cfg.instrucao ? cfg.instrucao(it, tempo) :
            ((window.VIDEO && window.VIDEO.lingua_ecra === 'pt-BR') ? 'Escolha a sua resposta: ' + (it.opcoes.length > 3 ? '<b>A</b>, <b>B</b>, <b>C</b> ou <b>D</b>' : '<b>A</b>, <b>B</b> ou <b>C</b>') + '. Você tem <b>' + tempo + ' segundos</b>!' : 'Escolhe a tua resposta: ' + (it.opcoes.length > 3 ? '<b>A</b>, <b>B</b>, <b>C</b> ou <b>D</b>' : '<b>A</b>, <b>B</b> ou <b>C</b>') + '. Tens <b>' + tempo + ' segundos</b>!');
          $('coruja').classList.remove('festa'); $('boa').classList.remove('on');
          $('coruja').dataset.estado = f.tipo === 'contagem' ? 'p' : 'n';
          ops.forEach((o) => { o.classList.remove('certa', 'errada', 'destaque'); o.classList.add('pop-entrada'); window.since(o, leitura.ini); });
          window.since($('midia'), leitura.ini);
        }
        if (f.tipo === 'leitura') {
          tm.classList.remove('rodar');
          if (ops.length && leitura.opcoes_ms) {
            /* v3.3: as opções entram UMA A UMA, no instante em que a voz diz a letra (tempos reais do áudio) */
            const om = leitura.opcoes_ms, dur = f.fim - f.ini;
            ops.forEach((o, k) => {
              const ini = om[k], fim = k < ops.length - 1 ? om[k + 1] : dur;
              o.style.setProperty('--i', '0');
              window.since(o, leitura.ini + ini);
              o.classList.toggle('destaque', local >= ini && local < fim);
            });
          } else if (ops.length && /^(abcd|tres|duo)$/.test(opc.tipo)) {
            const { total, pos } = posicoesLetras(it.narracao, ops.length), dur = f.fim - f.ini;
            ops.forEach((o, k) => {
              if (pos[k] < 0) return;
              const ini = dur * (pos[k] / total), fim = k < ops.length - 1 && pos[k + 1] > 0 ? dur * (pos[k + 1] / total) : dur;
              o.classList.toggle('destaque', local >= ini && local < fim);
            });
          }
        }
        if (f.tipo === 'contagem') {
          if (!tm.classList.contains('rodar')) tm.classList.add('rodar');
          window.since(tm, f.ini);
        }
        if (f.tipo === 'revelacao') {
          tm.classList.add('rodar'); window.since(tm, cont.ini);
          stage.classList.add('revelando');
          const k = opc.correta ? opc.correta(it) : -1;
          ops.forEach((o, j) => {
            o.classList.remove('pop-entrada', 'destaque');
            if (k >= 0) { o.classList.add(j === k ? 'certa' : 'errada'); window.since(o, f.ini); }
          });
          const fx = $('faixa'); fx.className = 'faixa vidro ok'; window.since(fx, f.ini);
          $('ficone').textContent = '✔';
          $('ftexto').innerHTML = cfg.revelacao(it, k);
          const co = $('coruja'); co.classList.add('festa'); window.since(co, f.ini + 150);
          co.dataset.estado = 'f';
          const b = $('boa'); b.classList.add('on'); window.since(b, f.ini + 150);
        }
        const rv = f.tipo === 'revelacao';
        ['midia', 'opcoes'].forEach((id) => $(id).classList.toggle('rev', rv));
        if (rv) document.querySelectorAll('.resp-big,.alvo').forEach((e) => window.since(e, f.ini));
        if (cfg.aoFase) cfg.aoFase(f, local, it, ctx);
      }
    };
  }
  window.QF = { criar, url, esc, caixa, falta, dim, L, ICON_V, ICON_F, posicoesLetras };
})();

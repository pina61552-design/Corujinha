/* =====================================================================
   QUIZ FACTORY · player.js  (corre dentro do navegador, em todos os templates)
   Expõe window.renderAt(ms): põe o ecrã exatamente como deve estar nesse
   instante. O renderizador chama-a uma vez por fotograma. Assim o vídeo
   sai sempre certo, mesmo que o computador seja lento.
   Depende de: window.VIDEO (o JSON), window.TIMELINE e window.Template.
   ===================================================================== */
(function () {
  'use strict';
  const V = window.VIDEO, TL = window.TIMELINE;
  const $ = (s, r) => (r || document).querySelector(s);
  const params = new URLSearchParams(location.search);
  const stage = $('#stage');
  stage.dataset.formato = params.get('f') || '16x9';
  if (V && V.tema) stage.classList.add('tema-' + String(V.tema).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z]+/g, '-'));
  if (V && V.cor_tema) stage.style.setProperty('--tema', V.cor_tema);
  /* paleta própria do vídeo (varia o fundo de vídeo para vídeo): a,b,c = degradé; vidro/sombra = tom dos painéis */
  if (V && V.paleta) { const P = V.paleta, st = stage.style; st.setProperty('--fv1', P.a); st.setProperty('--fv2', P.b); st.setProperty('--fv3', P.c || P.a); if (P.vidro) st.setProperty('--vtint', P.vidro); if (P.sombra) st.setProperty('--vsombra', P.sombra); }
  /* fundo com fotografia (opcional): V.imagem_fundo. Move-se sempre (zoom lento) para o vídeo nunca ficar parado */
  if (V && V.imagem_fundo) {
    const foto = document.createElement('div');
    foto.className = 'fundo-foto';
    foto.style.backgroundImage = 'url("../../../' + V.imagem_fundo + '")';
    stage.insertBefore(foto, stage.querySelector('.fundo-tema'));
    const im = new Image();
    window.__imagensProntas = Promise.all([window.__imagensProntas || true, new Promise((r) => { im.onload = im.onerror = r; im.src = '../../../' + V.imagem_fundo; })]);
  }

  const GANCHOS = {
    1: 'Só <b>1%</b> acerta tudo! Será que és tu?',
    2: 'Se errares a 1ª, comenta <b>EU ERREI</b>!',
    3: 'A pergunta <b>3</b> vai te deixar de boca aberta!',
    4: 'Não passes sem responder, a <b>2ª</b> é impossível!'
  };
  const OWL = () => '<img class="cj" src="../../../assets/marca/corujinha3d.png" alt="">';
  const ACENTOS = { 1:'#8B5CF6',2:'#22D3EE',3:'#F59E0B',4:'#10B981',5:'#64748B',6:'#F97316',7:'#EF4444',8:'#EC4899',9:'#3B82F6',10:'#EAB308',11:'#14B8A6',12:'#A855F7',13:'#F43F5E',14:'#FACC15',15:'#84CC16' };
  if (V && !V.cor_tema && ACENTOS[V.modelo]) stage.style.setProperty('--tema', ACENTOS[V.modelo]);
  { const im = new Image(); window.__imagensProntas = Promise.all([window.__imagensProntas || true, new Promise((r) => { im.onload = im.onerror = r; im.src = '../../../assets/marca/corujinha3d.png'; })]); }
  /* fala: --fala (0..1) segue o volume da voz (data/<id>.fala.json); sem ficheiro, boca falsa durante as falas */
  const FALA = window.FALA;
  function falaEm(t, tipo) {
    if (FALA && FALA.v) { const k = t / FALA.passo_ms, i = Math.floor(k), a = FALA.v[i] || 0, b = FALA.v[i + 1] || 0; return a + (b - a) * (k - i); }
    if (tipo === 'abertura' || tipo === 'leitura' || tipo === 'final') return Math.min(1, Math.abs(Math.sin(t / 95)) * 0.65 + Math.abs(Math.sin(t / 41)) * 0.35);
    return 0;
  }
  const SVG_MAO = '<svg viewBox="0 0 120 150"><g fill="#FFE2C6" stroke="#7A4A2A" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round">' +
    '<rect x="46" y="6" width="26" height="86" rx="13"/>' +
    '<path d="M30 84Q30 70 46 72L72 72Q98 72 98 100L98 128Q98 146 80 146L54 146Q36 146 30 128L16 102Q11 90 24 87Q33 86 38 95Z"/>' +
    '<path d="M60 96v26M74 96v26" fill="none" stroke-width="3.5" opacity=".5"/></g></svg>';
  const ICONES = '<div class="gosto"><i><svg viewBox="0 0 24 24"><path d="M7 11v9H4v-9h3zm0 0l4-8a2 2 0 0 1 2 2v4h6a2 2 0 0 1 2 2.3l-1.2 6A2 2 0 0 1 17.8 20H7"/></svg></i>Gosto</div>' +
    '<div><i><svg viewBox="0 0 24 24"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg></i>Comentar</div>' +
    '<div><i><svg viewBox="0 0 24 24"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7M16 6l-4-4-4 4M12 2v14"/></svg></i>Partilhar</div>';

  /* ---- cenas (abertura e final) ---- */
  const cena = document.createElement('div');
  cena.id = 'cena'; cena.className = 'cena';
  stage.appendChild(cena);
  function montarCena(tipo) {
    cena.className = 'cena on ' + tipo;
    if (tipo === 'abertura') {
      cena.innerHTML = '<div class="coruja-grande">' + OWL() + '</div><div class="gancho">' + (V.gancho_texto || GANCHOS[V.gancho] || GANCHOS[1]) + '</div>';
    } else {
      const br = V.lingua_ecra === 'pt-BR';
      const l1 = V.conclusao_texto || (V.modelo === 12 ? (br ? 'Qual foi o seu perfil?' : 'Qual foi o teu perfil?') : (br ? 'Quantas você acertou?' : 'Quantas acertaste?'));
      const IC = {
        comenta: '<svg viewBox="0 0 24 24"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>',
        segue: '<svg viewBox="0 0 24 24"><circle cx="10" cy="8" r="4"/><path d="M3 20c0-4 3-6 7-6s7 2 7 6M19 7v6M16 10h6"/></svg>',
        partilha: '<svg viewBox="0 0 24 24"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7M16 6l-4-4-4 4M12 2v14"/></svg>',
        desafia: '<svg viewBox="0 0 24 24"><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></svg>'
      };
      const cartao = (k, nome, txt) => '<div class="cta c-' + k + '"><i>' + IC[k] + '</i><b>' + nome + '</b><span>' + txt + '</span></div>';
      cena.innerHTML = '<div class="coruja-grande acena">' + OWL() + '</div><div class="l1">' + l1 + '</div>' +
        '<div class="ctas">' + cartao('comenta', 'COMENTA', br ? 'o seu resultado' : 'o teu resultado') + cartao('segue', 'SEGUE', 'o perfil') +
        cartao('partilha', br ? 'COMPARTILHA' : 'PARTILHA', br ? 'com os amigos' : 'com amigos') + cartao('desafia', 'DESAFIA', 'um amigo') + '</div>';
    }
  }
  function sinceAttr(el, ms) { el.dataset.since = String(Math.round(ms)); }
  window.since = sinceAttr;

  /* ---- fase ativa ---- */
  function faseEm(t) {
    const fs = TL.fases;
    for (let i = fs.length - 1; i >= 0; i--) if (t >= fs[i].ini) return fs[i];
    return fs[0];
  }
  let ultimo = { tipo: null, item: null };
  function entrar(f) {
    const ehCena = f.tipo === 'abertura' || f.tipo === 'final';
    if (ehCena) {
      montarCena(f.tipo);
      sinceAttr(cena, f.ini);
    } else {
      cena.className = 'cena';
      if (f.item !== ultimo.item || ultimo.tipo === 'abertura' || ultimo.tipo === 'final' || ultimo.tipo === null) window.Template.montar(f.item);
    }
    stage.classList.toggle('em-cena', ehCena);
    ultimo = { tipo: f.tipo, item: f.item };
  }

  /* ---- animações: cada uma é posta no instante certo (nunca "em tempo real") ---- */
  function sincronizar(t) {
    document.getAnimations().forEach((a) => {
      const el = a.effect && a.effect.target;
      if (!el) return;
      const h = el.closest ? el.closest('[data-since]') : null;
      const desde = h ? +h.dataset.since : 0;
      try { a.pause(); a.currentTime = Math.max(0, t - desde); } catch (e) {}
    });
  }

  window.renderAt = function (t) {
    const f = faseEm(t);
    if (f.tipo !== ultimo.tipo || f.item !== ultimo.item) entrar(f);
    const local = t - f.ini;
    if (f.tipo === 'abertura') {
      cena.classList.add('gancho-on');   // sem introdução: o gancho aparece logo no segundo 0
      const g = $('.gancho', cena); if (g) sinceAttr(g, f.ini);
    } else if (f.tipo === 'final') {
      /* o fecho é todo animação CSS relativa ao início da cena (data-since) */
    } else {
      window.Template.fase(f, local, t);
    }
    stage.style.setProperty('--fala', falaEm(t, f.tipo).toFixed(3));
    sincronizar(t);
    return f.tipo;
  };

  function fit() { const s = Math.min(innerWidth / stage.offsetWidth, innerHeight / stage.offsetHeight); stage.style.transform = 'translate(-50%,-50%) scale(' + s + ')'; }
  addEventListener('resize', fit); fit();
  window.__duracao = TL.duracao_ms;
  window.__pronto = true;
})();

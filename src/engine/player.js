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
  /* fundos animados melhores: 5 estilos (aurora, grelha, raios, ondas, hexagonos). V.fundo_estilo escolhe; sem campo, rodam pelo id do vídeo */
  { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '../../components/fundos.css'; document.head.appendChild(l);
    const ESTILOS = ['aurora', 'grelha', 'raios', 'ondas', 'hexagonos'];
    let est = V && V.fundo_estilo;
    if (est !== 'nenhum') {
      if (!est || ESTILOS.indexOf(est) < 0) { let h = 0; const k = String((V && (V.id || V.video_id || V.tema)) || 'x'); for (let i = 0; i < k.length; i++) h = (h * 31 + k.charCodeAt(i)) >>> 0; est = ESTILOS[h % ESTILOS.length]; }
      const fx = document.createElement('div'); fx.className = 'fundo-extra fx-' + est; fx.innerHTML = '<i></i><i></i><i></i>';
      const alvo = stage.querySelector('.fundo-tema'); stage.insertBefore(fx, alvo ? alvo.nextSibling : stage.firstChild);
    }
    /* fecho 3D (YouTube): carrega o Three.js local só quando V.fecho === 'youtube' */
    if (V && V.fecho === 'youtube') {
      window.__imagensProntas = Promise.all([window.__imagensProntas || true, new Promise((r) => { const sc = document.createElement('script'); sc.src = '../../../assets/vendor/three.min.js'; sc.onload = sc.onerror = r; document.head.appendChild(sc); })]);
    }
  }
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

  /* ---- Fecho 3D do YouTube: botão SUBSCREVER (Three.js), clique, sino a tocar. Função pura do tempo local (ms) ---- */
  function criarYT3D(canvas, br) {
    if (!window.THREE) return null;
    const T = window.THREE, W = canvas.width, H = canvas.height;
    const r = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
    r.setPixelRatio(1); r.setSize(W, H, false);
    const sc = new T.Scene(), cam = new T.PerspectiveCamera(30, W / H, 0.1, 100); cam.position.set(0, 0, 11.5);
    sc.add(new T.AmbientLight(0xffffff, 0.75));
    const l1 = new T.DirectionalLight(0xffffff, 1.1); l1.position.set(-4, 6, 8); sc.add(l1);
    const l2 = new T.PointLight(0xff6a6a, 1.2, 40); l2.position.set(6, -3, 6); sc.add(l2);
    const rr = (w, h, rad) => { const s = new T.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + rad, y); s.lineTo(x + w - rad, y); s.quadraticCurveTo(x + w, y, x + w, y + rad); s.lineTo(x + w, y + h - rad); s.quadraticCurveTo(x + w, y + h, x + w - rad, y + h); s.lineTo(x + rad, y + h); s.quadraticCurveTo(x, y + h, x, y + h - rad); s.lineTo(x, y + rad); s.quadraticCurveTo(x, y, x + rad, y); return s; };
    const mk = (cor) => new T.MeshStandardMaterial({ color: cor, roughness: 0.32, metalness: 0.15 });
    const ext = { depth: 0.7, bevelEnabled: true, bevelThickness: 0.18, bevelSize: 0.18, bevelSegments: 6, curveSegments: 16 };
    const matBtn = mk(0xe62117);
    const btn = new T.Mesh(new T.ExtrudeGeometry(rr(6.4, 2.1, 0.9), ext), matBtn);
    const grp = new T.Group(); grp.add(btn);
    /* texto SUBSCREVER desenhado em canvas 2D e posto como textura numa face */
    const tc = document.createElement('canvas'); tc.width = 1024; tc.height = 256; const g = tc.getContext('2d');
    const tex = new T.CanvasTexture(tc);
    function pintar(inscrito) {
      g.clearRect(0, 0, 1024, 256); g.fillStyle = '#fff'; g.font = '900 120px Inter, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(inscrito ? (br ? 'INSCRITO' : 'SUBSCRITO') : (br ? 'INSCREVA-SE' : 'SUBSCREVER'), 560, 134);
      g.beginPath(); g.moveTo(92, 70); g.lineTo(92, 190); g.lineTo(190, 130); g.closePath(); if (!inscrito) g.fill();
      if (inscrito) { g.lineWidth = 22; g.strokeStyle = '#fff'; g.lineCap = 'round'; g.beginPath(); g.moveTo(80, 135); g.lineTo(125, 180); g.lineTo(205, 80); g.stroke(); }
      tex.needsUpdate = true;
    }
    const face = new T.Mesh(new T.PlaneGeometry(5.8, 1.45), new T.MeshBasicMaterial({ map: tex, transparent: true }));
    face.position.set(0, 0, 0.9); grp.add(face);
    grp.position.set(-1.7, 0, 0); sc.add(grp);
    /* sino */
    const sino = new T.Group(), ouro = mk(0xfacc15);
    const corpo = new T.Mesh(new T.SphereGeometry(0.9, 32, 24, 0, Math.PI * 2, 0, Math.PI * 0.62), ouro); corpo.position.y = 0.15;
    const aba = new T.Mesh(new T.CylinderGeometry(0.92, 1.25, 0.55, 32, 1, true), ouro); aba.material.side = T.DoubleSide; aba.position.y = -0.55;
    const bor = new T.Mesh(new T.TorusGeometry(1.25, 0.1, 12, 40), ouro); bor.rotation.x = Math.PI / 2; bor.position.y = -0.83;
    const bad = new T.Mesh(new T.SphereGeometry(0.28, 16, 12), ouro); bad.position.y = -1.05;
    const topo = new T.Mesh(new T.SphereGeometry(0.14, 12, 10), ouro); topo.position.y = 1.0;
    const pivo = new T.Group(); pivo.add(corpo, aba, bor, bad, topo); sino.add(pivo); sino.position.set(3.9, 0.1, 0.4); sino.scale.setScalar(0.95); sc.add(sino);
    const ond = []; for (let i = 0; i < 3; i++) { const o = new T.Mesh(new T.TorusGeometry(1.1 + i * 0.5, 0.045, 8, 40, Math.PI * 0.5), new T.MeshBasicMaterial({ color: 0xfacc15, transparent: true, opacity: 0 })); o.position.copy(sino.position); sc.add(o); ond.push(o); }
    /* cursor (mão simples: seta) */
    const cur = new T.Mesh(new T.ConeGeometry(0.32, 0.9, 3), new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4 })); cur.rotation.z = Math.PI * 0.82; sc.add(cur);
    /* confetes (função do tempo, sem aleatório de execução) */
    const N = 90, conf = []; let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < N; i++) { const m = new T.Mesh(new T.PlaneGeometry(0.2, 0.12), new T.MeshBasicMaterial({ color: [0xfacc15, 0xff5a5a, 0x4ade80, 0x60a5fa, 0xffffff][i % 5], side: T.DoubleSide, transparent: true })); m.userData = { a: rnd() * 6.28, v: 2.2 + rnd() * 3.5, s: rnd() * 6, w: 4 + rnd() * 8 }; m.visible = false; sc.add(m); conf.push(m); }
    const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3), back = (x) => { x = Math.min(1, Math.max(0, x)); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
    let estado = -1;
    return function (ms) {
      const s = Math.max(0, ms) / 1000;
      const ent = back(s / 0.7);                                   // entra com ressalto
      const clique = 2.0, press = Math.exp(-Math.pow((s - clique) / 0.1, 2));
      const insc = s >= clique + 0.08;
      if (estado !== (insc ? 1 : 0)) { estado = insc ? 1 : 0; pintar(insc); }
      matBtn.color.setHex(insc ? 0x4b5563 : 0xe62117);
      grp.scale.setScalar(Math.max(0.001, ent) * (1 - 0.08 * press));
      grp.rotation.y = Math.sin(s * 1.3) * 0.22 + (1 - ease(s / 0.8)) * 1.6;
      grp.rotation.x = -0.12 + Math.sin(s * 1.7) * 0.05;
      grp.position.y = Math.sin(s * 2.2) * 0.12;
      /* cursor: chega de baixo à direita, carrega e sai */
      const ap = ease((s - 1.0) / 0.9), sai = ease((s - 2.5) / 0.6);
      cur.position.set(-1.7 + 2.6 * (1 - ap) + 3 * sai, -0.2 - 2.4 * (1 - ap) - 1.5 * sai, 1.9); cur.visible = s > 1.0 && s < 3.2;
      cur.scale.setScalar(1 - 0.18 * press);
      /* sino: aparece, depois toca com balanço decrescente */
      const sa = ease((s - 2.5) / 0.5); sino.scale.setScalar(0.95 * Math.max(0.001, sa));
      const toc = Math.max(0, s - 2.9); pivo.rotation.z = Math.sin(toc * 16) * 0.5 * Math.exp(-toc * 0.75) * (s > 2.9 ? 1 : 0);
      sino.position.y = 0.1 + Math.sin(s * 2) * 0.05;
      ond.forEach((o, i) => { const q = ((s - 2.9 - i * 0.18) % 1.1 + 1.1) % 1.1; const on = s > 2.9 ? 1 : 0; o.material.opacity = on * Math.max(0, 0.9 - q) ; o.scale.setScalar(1 + q * 0.9); o.rotation.z = Math.PI * 0.45 - 0.3; });
      /* confetes ao clicar */
      const tc2 = s - clique;
      conf.forEach((m) => { const u = m.userData; if (tc2 < 0 || tc2 > 3.2) { m.visible = false; return; } m.visible = true;
        const x = Math.cos(u.a) * u.v * tc2 * 0.9 - 1.7, y = Math.sin(u.a) * u.v * tc2 * 0.9 - 4.2 * tc2 * tc2 * 0.35;
        m.position.set(x, y, 1.2); m.rotation.set(tc2 * u.w, tc2 * u.w * 0.7, u.s); m.material.opacity = Math.max(0, 1 - tc2 / 3.2); });
      r.render(sc, cam);
    };
  }
  function montarCena(tipo) {
    cena.className = 'cena on ' + tipo;
    if (tipo === 'abertura') {
      cena.innerHTML = '<div class="coruja-grande">' + OWL() + '</div><div class="gancho">' + (V.gancho_texto || GANCHOS[V.gancho] || GANCHOS[1]) + '</div>';
    } else {
      const br = V.lingua_ecra === 'pt-BR';
      if (V.fecho === 'youtube') {
        cena.classList.add('yt');
        cena.innerHTML = '<div class="yt-titulo">' + (V.conclusao_texto || (br ? 'Gostou? <b>Inscreva-se</b> no canal!' : 'Gostaste? <b>Subscreve</b> o canal!')) + '</div>' +
          '<canvas class="yt3d" width="1500" height="560"></canvas>' +
          '<div class="yt-sub">' + (br ? 'Ative o sininho 🔔 e comente quantas você acertou!' : 'Ativa o sininho 🔔 e comenta quantas acertaste!') + '</div>';
        window.__yt3d = criarYT3D($('canvas.yt3d', cena), br);
        return;
      }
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
      if (window.__yt3d) window.__yt3d(t - f.ini);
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

#!/usr/bin/env python3
"""Miniaturas REALISTAS por rede (so Pillow, sem marca de agua).
Uso: python3 scripts/miniatura_real.py data/quiz_XXX.json [--rede pagina|instagram|tiktok|youtube|perfil|todas] [--saida pasta]
 - Fotos realistas FLUX vem da Release 'fotos-miniaturas' (pasta FOTOS_DIR, por defeito .fotos).
 - Cada rede tem um layout proprio; o texto muda por tipo de quiz e por rede.
 - Video 16:9 (longo do YouTube) -> 1280x720 (so a rede 'youtube'); o resto -> 1080x1920.
 - Bandeiras: usa bandeiras reais de assets/bandeiras (nunca desenhadas pelo FLUX).
Saida: <saida>/<video_id>_<rede>.jpg"""
import json, os, re, sys, random, argparse
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOTOS = os.environ.get('FOTOS_DIR', os.path.join(R, '.fotos'))
REDES = ['pagina', 'instagram', 'tiktok', 'youtube', 'perfil']

def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def fonte(t): return ImageFont.truetype(os.path.join(R, 'assets', 'fontes', 'inter-900.ttf'), int(t))
_d = ImageDraw.Draw(Image.new('RGB', (4, 4)))
def quebrar(s, f, larg):
    lin, cur = [], ''
    for p in s.split():
        t = (cur + ' ' + p).strip()
        if _d.textlength(t, font=f) <= larg or not cur: cur = t
        else: lin.append(cur); cur = p
    lin.append(cur); return lin
def ajustar(s, larg, alt, tams, maxl=4):
    for t in tams:
        f = fonte(t); l = []
        for bloco in s.split('\n'): l += quebrar(bloco, f, larg)
        if len(l) <= maxl and len(l) * t * 1.05 <= alt and max(_d.textlength(x, font=f) for x in l) <= larg: return f, l, t
    t = tams[-1]; f = fonte(t); l = []
    for bloco in s.split('\n'): l += quebrar(bloco, f, larg)
    return f, l, t

# ---------- escolha da foto ----------
TEMAS = [('geografia', ['geografia', 'planeta terra', 'oceanos', 'america', 'américa', 'ásia', 'asia', 'capitais', 'brasil', 'europa', 'áfrica', 'africa']),
         ('historia', ['história', 'historia', 'roma', 'egito', 'mitologia', 'revolução', 'revolucao', 'literatura']),
         ('fisica', ['física', 'fisica', 'espaço', 'espaco', 'sistema solar', 'matemática', 'matematica']),
         ('quimica', ['química', 'quimica', 'biologia', 'ciência', 'ciencia', 'descobertas', 'corpo humano', 'alimenta', 'culinária', 'culinaria']),
         ('informatica', ['informática', 'informatica', 'tecnologia', 'invenç', 'invenc', 'idiomas'])]
POR_TIPO = {'verdadeiro-falso': 'vf', 'verdade-ou-mentira': 'vm', 'niveis': 'niveis', 'relampago': 'relampago', 'ache-o-erro': 'erro',
            'complete-a-palavra': 'palavra', 'personalidade': 'personalidade', 'quem-sou-eu': 'quemsou', 'logotipo-personagem': 'logotipo'}
def chave_foto(V):
    t = V.get('tipo', '')
    if t in POR_TIPO: return POR_TIPO[t]
    tema = str(V.get('tema', '')).lower()
    for k, ws in TEMAS:
        if any(w in tema for w in ws): return k
    return 'multipla'
def abrir_foto(V):
    cont = [q for q in (V.get('conteudo') or []) if isinstance(q, dict)]
    # sombra / zoom: usar a imagem do proprio video, se existir no repositorio
    if V.get('tipo') in ('sombra', 'zoom') and cont:
        for k in ('imagem_real', 'imagem'):
            p = os.path.join(R, cont[0].get(k, '') or '')
            if cont[0].get(k) and os.path.isfile(p): return Image.open(p).convert('RGB')
    p = os.path.join(FOTOS, chave_foto(V) + '.jpg')
    if os.path.isfile(p): return Image.open(p).convert('RGB')
    return Image.new('RGB', (1080, 1920), (30, 20, 80))

def bandeiras_reais(V, n=4):
    cont = [q for q in (V.get('conteudo') or []) if isinstance(q, dict)]
    ims = []
    for q in cont:
        p = os.path.join(R, q.get('imagem', '') or '')
        if q.get('imagem', '').startswith('assets/bandeiras') and os.path.isfile(p): ims.append(Image.open(p).convert('RGBA'))
        if len(ims) == n: break
    return ims

# ---------- textos por tipo e por rede ----------
H = {  # tipo: {rede: texto}   (\n = quebra)
 'multipla': {'pagina': 'QUANTAS\nVOCÊ ACERTA?', 'instagram': 'SABE\nTUDO?', 'tiktok': 'ACERTA\nTODAS?', 'youtube': 'QUIZ DIFÍCIL!', 'perfil': 'TESTE SEU\nCONHECIMENTO'},
 'tematico': {'pagina': 'SÓ 1% ACERTA\nTUDO', 'instagram': 'QUIZ\nDESAFIO', 'tiktok': 'CONSEGUE\nGABARITAR?', 'youtube': 'QUIZ IMPOSSÍVEL?', 'perfil': 'VOCÊ É\nCRAQUE?'},
 'verdadeiro-falso': {'pagina': 'VERDADE\nOU FALSO?', 'instagram': 'V OU F?', 'tiktok': 'MITO OU\nFATO?', 'youtube': 'VERDADEIRO\nOU FALSO', 'perfil': 'VERDADE\nOU MENTIRA?'},
 'verdade-ou-mentira': {'pagina': 'VERDADE\nOU MENTIRA?', 'instagram': 'É VERDADE?', 'tiktok': 'ACREDITA\nNISSO?', 'youtube': 'VERDADE OU\nMENTIRA?', 'perfil': 'CONSEGUE\nDESCOBRIR?'},
 'niveis': {'pagina': 'NÍVEL\nIMPOSSÍVEL', 'instagram': 'ATÉ QUE\nNÍVEL VAI?', 'tiktok': 'NÍVEL 1\nAO 10', 'youtube': 'CHEGA AO\nÚLTIMO NÍVEL?', 'perfil': 'QUE NÍVEL\nVOCÊ É?'},
 'relampago': {'pagina': 'RELÂMPAGO!', 'instagram': 'RÁPIDO!', 'tiktok': 'EM 3\nSEGUNDOS!', 'youtube': 'QUIZ RELÂMPAGO', 'perfil': 'SEJA\nRÁPIDO!'},
 'ache-o-erro': {'pagina': 'ACHE\nO ERRO', 'instagram': 'ONDE ESTÁ\nO ERRO?', 'tiktok': 'VÊ O\nERRO?', 'youtube': 'ACHE O ERRO!', 'perfil': 'CONSEGUE\nVER O ERRO?'},
 'complete-a-palavra': {'pagina': 'COMPLETE\nA PALAVRA', 'instagram': 'QUE LETRA\nFALTA?', 'tiktok': 'DESCUBRA\nA PALAVRA', 'youtube': 'COMPLETE!', 'perfil': 'QUAL É A\nPALAVRA?'},
 'personalidade': {'pagina': 'QUE PERFIL\nÉ VOCÊ?', 'instagram': 'QUEM\nÉ VOCÊ?', 'tiktok': 'TESTE DE\nPERSONALIDADE', 'youtube': 'QUAL É O\nSEU PERFIL?', 'perfil': 'DESCUBRA\nQUEM É'},
 'quem-sou-eu': {'pagina': 'QUEM\nSOU EU?', 'instagram': 'ADIVINHA\nQUEM SOU', 'tiktok': 'SOU EU\nUM...?', 'youtube': 'QUEM SOU EU?', 'perfil': 'DESCUBRA\nQUEM SOU'},
 'logotipo-personagem': {'pagina': 'QUE MARCA\nÉ ESTA?', 'instagram': 'CONHECE\nA MARCA?', 'tiktok': 'ADIVINHA\nA MARCA', 'youtube': 'QUE MARCA É?', 'perfil': 'CONHECE\nESTA MARCA?'},
 'bandeiras': {'pagina': 'DE QUE PAÍS\nÉ A BANDEIRA?', 'instagram': 'CONHECE\nAS BANDEIRAS?', 'tiktok': 'APOSTO QUE\nVOCÊ ERRA', 'youtube': 'BANDEIRAS!', 'perfil': 'QUE PAÍS\nÉ ESTE?'},
 'emojis': {'pagina': 'ADIVINHE\nPELOS EMOJIS', 'instagram': 'EMOJIS\nDESAFIO', 'tiktok': 'QUE FILME\nÉ ESTE?', 'youtube': 'ADIVINHA PELOS EMOJIS', 'perfil': 'DECIFRE\nOS EMOJIS'},
 'sombra': {'pagina': 'QUEM É\nA SOMBRA?', 'instagram': 'ADIVINHA\nPELA SOMBRA', 'tiktok': 'QUE ANIMAL\nÉ ESTE?', 'youtube': 'QUEM É A SOMBRA?', 'perfil': 'DESCUBRA\nO ANIMAL'},
 'zoom': {'pagina': 'QUE ANIMAL\nÉ ESTE?', 'instagram': 'ZOOM!\nQUEM É?', 'tiktok': 'ADIVINHA\nCOM ZOOM', 'youtube': 'QUE ANIMAL É?', 'perfil': 'CONSEGUE\nADIVINHAR?'},
}
CORES = {'pagina': ((255, 255, 255), (10, 20, 90), (255, 90, 150)), 'instagram': ((255, 245, 90), (90, 0, 110), (30, 10, 80)),
         'tiktok': ((255, 255, 255), (255, 0, 120), (0, 220, 200)), 'youtube': ((255, 235, 60), (0, 0, 0), (220, 38, 38)),
         'perfil': ((255, 255, 255), (20, 40, 10), (22, 163, 74))}

def texto(d, xy, s, f, fill, stroke, sw, anchor='ma', rot=0, im=None):
    d.text((xy[0] + 6, xy[1] + 9), s, font=f, fill=(0, 0, 0, 160), anchor=anchor, stroke_width=sw + 2, stroke_fill=(0, 0, 0, 160), align='center')
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke, align='center')
def linhas(d, cx, y, lin, f, t, fill, stroke, sw, alt_fill=None):
    for i, l in enumerate(lin):
        texto(d, (cx, y), l, f, alt_fill if (alt_fill and i % 2 == 1) else fill, stroke, sw); y += int(t * 1.08)
    return y
def selo(im, cx, cy, s, tam, cor, fc=(255, 255, 255)):
    d = ImageDraw.Draw(im, 'RGBA'); f = fonte(tam); w = d.textlength(s, font=f) + 70
    d.rounded_rectangle((cx - w / 2 + 5, cy - tam * .85 + 9, cx + w / 2 + 5, cy + tam * .85 + 9), 40, fill=(0, 0, 0, 120))
    d.rounded_rectangle((cx - w / 2, cy - tam * .85, cx + w / 2, cy + tam * .85), 40, fill=cor, outline=(255, 255, 255), width=6)
    d.text((cx, cy + 2), s, font=f, fill=fc, anchor='mm')
def cobrir(ft, W, Hh, zoom=1.0, cy=.5, cx=.5):
    e = max(W / ft.width, Hh / ft.height) * zoom; w, h = round(ft.width * e), round(ft.height * e)
    ft = ft.resize((w, h), Image.LANCZOS); l = int((w - W) * cx); t = int((h - Hh) * cy)
    return ft.crop((l, t, l + W, t + Hh))
def degrade(im, y0, y1, a0, a1, cor=(0, 0, 0)):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for y in range(max(0, int(y0)), min(im.height, int(y1))):
        t = (y - y0) / max(1, (y1 - y0)); d.line([(0, y), (im.width, y)], fill=cor + (int(a0 + (a1 - a0) * t),))
    im.alpha_composite(L); return im
def marca(im, x, y, alt):
    p = os.path.join(R, 'assets', 'marca', 'corujinha3d.png')
    if not os.path.isfile(p): return im
    c = Image.open(p).convert('RGBA'); c = c.resize((round(c.width * alt / c.height), alt), Image.LANCZOS)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (x + 8, y + 14), c.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(c, (x, y)); return im
def fundo_foto(V, W, Hh, zoom=1.0, cy=.5):
    if V.get('tipo') == 'bandeiras':
        im = Image.new('RGBA', (W, Hh), (14, 24, 70, 255)); fl = bandeiras_reais(V)
        if W < Hh:
            cw = (W - 200) // 2; gap = 40; ox = (W - 2 * cw - gap) // 2; oy = int(Hh * .26)
        else:
            cw = int(W * .30); gap = 30; ox = int(W * .36); oy = 70
        bs = [b.resize((cw, int(cw * b.height / b.width)), Image.LANCZOS) for b in fl]
        y = oy
        for r in range(0, len(bs), 2):
            lin = bs[r:r + 2]; alt = max(b.height for b in lin)
            for k, b in enumerate(lin):
                x = ox + k * (cw + gap); yy = y + (alt - b.height) // 2
                sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 160), (x + 8, yy + 14), b.split()[3]); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
                im.alpha_composite(b, (x, yy))
            y += alt + gap
        return im
    return cobrir(abrir_foto(V), W, Hh, zoom, cy).convert('RGBA')

def n_perg(V): return V.get('total_perguntas') or len([q for q in (V.get('conteudo') or []) if isinstance(q, dict)])
def tema_txt(V): return str(V.get('tema', '')).upper()
def headline(V, rede):
    t = V.get('tipo', 'multipla'); d = H.get(t) or H['multipla']; s = d.get(rede) or d['pagina']
    if t == 'multipla' and rede == 'youtube':
        nq = n_perg(V); s = f'{nq} PERGUNTAS\n{tema_txt(V)}' if nq >= 8 else f'QUIZ DE\n{tema_txt(V)}'
    if V.get('lingua_ecra') != 'pt-BR':  # PT-AO: tratamento por "tu"
        for a, b in [('QUANTAS\nVOCÊ ACERTA?', 'QUANTAS\nACERTAS?'), ('VOCÊ É\nCRAQUE?', 'ÉS\nCRAQUE?'), ('QUE PERFIL\nÉ VOCÊ?', 'QUE PERFIL\nÉS TU?'),
                     ('QUEM\nÉ VOCÊ?', 'QUEM\nÉS TU?'), ('APOSTO QUE\nVOCÊ ERRA', 'APOSTO QUE\nERRAS'), ('SEU\nCONHECIMENTO', 'TEU\nCONHECIMENTO')]:
            s = s.replace(a, b)
        s = re.sub(r'\b(SABE|ACERTA|CONHECE|CONSEGUE|CHEGA)\b', lambda m: m.group(1) + 'S', s)
        s = re.sub(r'\bDESCUBRA\b', 'DESCOBRE', s); s = re.sub(r'\bADIVINHE\b', 'ADIVINHA', s); s = re.sub(r'\bCOMPLETE\b', 'COMPLETA', s); s = s.replace('SEJA\n', 'SÊ\n')
    return s

# ---------- layouts verticais ----------
def L_pagina(V, W, Hh):
    im = fundo_foto(V, W, Hh, 1.0, .5); degrade(im, Hh * .50, Hh, 0, 225)
    tx, st, bd = CORES['pagina']; s = headline(V, 'pagina')
    f, lin, t = ajustar(s, W - 120, 520, (170, 150, 130, 112), 3); d = ImageDraw.Draw(im, 'RGBA')
    y = Hh - len(lin) * int(t * 1.08) - 240; linhas(d, W / 2, y, lin, f, t, tx, st, 14)
    selo(im, W / 2, Hh - 120, f'{tema_txt(V)} • {n_perg(V)} PERGUNTAS', 46, bd); return im
def L_instagram(V, W, Hh):
    im = Image.new('RGBA', (W, Hh)); d = ImageDraw.Draw(im)
    for y in range(Hh):
        t = y / Hh; d.line([(0, y), (W, y)], fill=(int(255 - 165 * t), int(90 - 70 * t), int(150 + 10 * t), 255))
    ph = cobrir(abrir_foto(V), 960, 1050, 1.0, .45) if V.get('tipo') != 'bandeiras' else fundo_foto(V, 960, 1050).convert('RGB')
    m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 60, fill=255)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((70, 470, 1030, 1530), 60, fill=(0, 0, 0, 120)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.paste(ph, (60, 430), m); d = ImageDraw.Draw(im, 'RGBA')
    tx, st, bd = CORES['instagram']; f, lin, t = ajustar(headline(V, 'instagram'), W - 100, 330, (140, 120, 104, 90), 2)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(L); linhas(ld, W / 2, 110, lin, f, t, tx, st, 14); L = L.rotate(3, center=(W / 2, 250), resample=Image.BICUBIC); im.alpha_composite(L)
    selo(im, W / 2, 1700, f'{tema_txt(V)} • {n_perg(V)} PERGUNTAS', 46, bd); return im
def L_tiktok(V, W, Hh):
    im = fundo_foto(V, W, Hh, 1.45, .4); degrade(im, 0, Hh * .26, 190, 0); degrade(im, Hh * .60, Hh, 0, 235)
    d = ImageDraw.Draw(im, 'RGBA'); tx, st, bd = CORES['tiktok']
    texto(d, (W / 2, 150), f'{n_perg(V)} PERGUNTAS', fonte(120), bd, (0, 30, 40), 10)
    f, lin, t = ajustar(headline(V, 'tiktok'), W - 100, 520, (190, 170, 150, 126), 3)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(L); y = Hh - len(lin) * int(t * 1.08) - 200; linhas(ld, W / 2, y, lin, f, t, tx, st, 15)
    L = L.rotate(-3, center=(W / 2, Hh - 400), resample=Image.BICUBIC); im.alpha_composite(L)
    selo(im, W / 2, Hh - 90, tema_txt(V), 44, (255, 0, 120)); return im
def L_youtube_v(V, W, Hh):  # short do YouTube: foto em cima, faixa diagonal vermelha com texto
    im = fundo_foto(V, W, Hh, 1.0, .35); degrade(im, 0, Hh, 40, 90)
    tx, st, bd = CORES['youtube']; f, lin, t = ajustar(headline(V, 'youtube'), W - 140, 560, (180, 156, 132, 112), 3)
    bh = int(len(lin) * t * 1.1 + 110); ban = Image.new('RGBA', (int(W * 1.5), bh), bd + (255,)); b = ImageDraw.Draw(ban)
    b.rectangle((0, 0, ban.width, 16), fill=(255, 255, 255)); b.rectangle((0, bh - 16, ban.width, bh), fill=(255, 255, 255))
    linhas(b, ban.width / 2, 50, lin, f, t, tx, st, 12)
    ban = ban.rotate(-5, expand=True, resample=Image.BICUBIC); sh = Image.new('RGBA', ban.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 160), (8, 16), ban.split()[3])
    px, py = (W - ban.width) // 2, int(Hh * .60); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (max(0, px), py)); im.alpha_composite(ban, (px, py)) if px >= 0 else im.paste(ban, (px, py), ban)
    selo(im, 300, 130, f'QUIZ • {tema_txt(V)}', 44, (255, 255, 255), (20, 20, 40)); return im
def L_perfil(V, W, Hh):  # quadro de abertura do video no perfil pessoal (a miniatura vai no inicio do video)
    im = fundo_foto(V, W, Hh, 1.0, .5); degrade(im, 0, Hh * .32, 200, 0); degrade(im, Hh * .62, Hh, 0, 230, (10, 30, 10))
    d = ImageDraw.Draw(im, 'RGBA'); tx, st, bd = CORES['perfil']
    f, lin, t = ajustar(headline(V, 'perfil'), W - 120, 420, (150, 132, 116, 100), 3); linhas(d, W / 2, 140, lin, f, t, tx, st, 13)
    selo(im, W / 2, Hh - 240, f'{n_perg(V)} PERGUNTAS • VEJA ATÉ AO FIM', 40, bd)
    marca(im, W // 2 - 190, Hh - 760, 380) if False else None
    return im
# ---------- layout horizontal (YouTube 16:9) ----------
def L_youtube_h(V, W=1280, Hh=720):
    im = fundo_foto(V, W, Hh, 1.0, .45); L = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    for x in range(int(W * .72)):
        ld.line([(x, 0), (x, Hh)], fill=(0, 0, 0, int(210 * (1 - x / (W * .72)) ** 1.1)))
    im.alpha_composite(L); d = ImageDraw.Draw(im, 'RGBA'); tx, st, bd = CORES['youtube']
    f, lin, t = ajustar(headline(V, 'youtube'), int(W * .62), 420, (110, 98, 88, 76, 66), 3)
    y = (Hh - len(lin) * int(t * 1.08)) // 2 - 10; ys = y
    for i, l in enumerate(lin): texto(d, (50, y), l, f, tx if i % 2 == 0 else (255, 255, 255), st, 12, 'la'); y += int(t * 1.08)
    d.rounded_rectangle((50, 36, 50 + _d.textlength(f'QUIZ • {tema_txt(V)}', font=fonte(40)) + 50, 110), 30, fill=bd)
    d.text((75, 73), f'QUIZ • {tema_txt(V)}', font=fonte(40), fill=(255, 255, 255), anchor='lm'); return im

def gerar(V, rede, saida):
    horizontal = '16:9' in str(V.get('formato', ''))
    if horizontal and rede == 'youtube': im = L_youtube_h(V)
    else:
        W, Hh = 1080, 1920
        im = {'pagina': L_pagina, 'instagram': L_instagram, 'tiktok': L_tiktok, 'youtube': L_youtube_v, 'perfil': L_perfil}[rede](V, W, Hh)
    os.makedirs(saida, exist_ok=True); p = os.path.join(saida, f"{V['video_id']}_{rede}.jpg")
    im.convert('RGB').save(p, quality=92, optimize=True); print('miniatura', rede, '->', p, os.path.getsize(p) // 1024, 'KB'); return p

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('json'); ap.add_argument('--rede', default='todas'); ap.add_argument('--saida', default=os.path.join(R, 'output', 'miniaturas_redes'))
    a = ap.parse_args(); V = json.load(open(a.json)); random.seed(V['video_id'])
    for r in (REDES if a.rede == 'todas' else [a.rede]): gerar(V, r, a.saida)

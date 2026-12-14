#!/usr/bin/env python3
"""Miniaturas do YouTube com VARIOS layouts (so Pillow, ~1 s, sem marca de agua).
Uso: python3 scripts/miniatura.py data/quiz_0XX.json [saida.jpg]
 - 16:9 (longos) -> 1280x720 | 9:16 (shorts) -> 1080x1920 | sempre JPG (<2 MB)
Layouts: classico, pergunta, versus, numero, relogio, foto, diagonal.
O layout sai do video_id (videos seguidos nunca repetem) ou de capa.layout no JSON.
A Corujinha esta sempre presente. Letras enormes, contorno grosso, legivel no telemovel."""
import json, math, os, random, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(sys.argv[1])); video_id = V['video_id']
vertical = '9:16' in str(V.get('formato', ''))
W, H = (1080, 1920) if vertical else (1280, 720)
saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'output', 'miniaturas', video_id + '.jpg')
os.makedirs(os.path.dirname(saida) or '.', exist_ok=True)
capa = V.get('capa', {}); cor = capa.get('cor', '#facc15'); pal = V.get('paleta', {}); br = V.get('lingua_ecra') == 'pt-BR'
cont = [q for q in (V.get('conteudo') or []) if isinstance(q, dict)]
random.seed(video_id)
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def fonte(t): return ImageFont.truetype(os.path.join(R, 'assets', 'fontes', 'inter-900.ttf'), t)
_d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
def quebrar(s, f, larg):
    lin, cur = [], ''
    for p in s.split():
        t = (cur + ' ' + p).strip()
        if _d.textlength(t, font=f) <= larg or not cur: cur = t
        else: lin.append(cur); cur = p
    lin.append(cur); return lin
def ajustar(s, larg, alt, tams, maxl=4):
    for t in tams:
        f = fonte(t); l = quebrar(s, f, larg)
        if len(l) <= maxl and len(l) * t * 1.04 <= alt and max(_d.textlength(x, font=f) for x in l) <= larg: return f, l, t
    t = tams[-1]; f = fonte(t); return f, quebrar(s, f, larg), t
def txt(d, xy, s, f, fill, anchor='la', sw=10, contorno=(18, 10, 40)):
    d.text((xy[0] + 5, xy[1] + 9), s, font=f, fill=(0, 0, 0, 150), anchor=anchor, stroke_width=sw + 3, stroke_fill=(0, 0, 0, 150))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=contorno)
def fundo(a, b, raios=True, centro=None):
    g = Image.linear_gradient('L').rotate(0 if vertical else 90).resize((W, H))
    bg = Image.composite(Image.new('RGB', (W, H), a), Image.new('RGB', (W, H), b), g).convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = centro or (W * .5, H * .5)
    if raios:
        for k in range(14):
            an = k * math.pi / 7; r = max(W, H)
            d.polygon([(cx, cy), (cx + r * math.cos(an), cy + r * math.sin(an)), (cx + r * math.cos(an + .17), cy + r * math.sin(an + .17))], fill=(255, 255, 255, 26))
    for _ in range(16):
        x, y, r = random.randint(0, W), random.randint(0, H), random.randint(30, 120)
        d.ellipse((x - r, y - r, x + r, y + r), fill=b + (random.randint(35, 80),))
    bg = Image.alpha_composite(bg, lay.filter(ImageFilter.GaussianBlur(10)))
    vig = Image.new('L', (W, H), 0); ImageDraw.Draw(vig).ellipse((-W * .25, -H * .25, W * 1.25, H * 1.25), fill=255)
    return Image.composite(bg, Image.new('RGBA', (W, H), (4, 8, 22, 255)), vig.filter(ImageFilter.GaussianBlur(120)))
def coruja(im, alt, x, y, brilho=True):
    c = Image.open(os.path.join(R, 'assets', 'marca', 'corujinha3d.png')).convert('RGBA')
    c = c.resize((round(c.width * alt / c.height), alt), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 70, 2))
    if x is None: x = (W - c.width) // 2
    if brilho:
        h = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(h).ellipse((x - 50, y + 20, x + c.width + 50, y + alt), fill=rgb(cor) + (110,))
        im = Image.alpha_composite(im, h.filter(ImageFilter.GaussianBlur(50)))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (x + 12, y + 22), c.split()[3])
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16))); im.paste(c, (x, y), c); return im
def etiqueta(im, x=None, y=None, tam=None):
    d = ImageDraw.Draw(im, 'RGBA'); f = fonte(tam or (66 if vertical else 50)); et = 'QUIZ · ' + str(V.get('tema', '')).upper()
    w = d.textlength(et, font=f) + 66; x = (W - w) / 2 if x is None else x; y = (120 if vertical else 36) if y is None else y
    d.rounded_rectangle((x + 4, y + 8, x + w + 4, y + 98), 45, fill=(0, 0, 0, 110)); d.rounded_rectangle((x, y, x + w, y + 90), 45, fill=rgb(cor))
    d.text((x + w / 2, y + 45), et, font=f, fill=(27, 37, 64), anchor='mm'); return im
TX = re.sub(r'<[^>]+>', '', capa.get('texto', V.get('titulo', ''))).upper()
A, B = rgb(pal.get('a', '#2e1065')), rgb(pal.get('b', '#6d28d9'))
def faixa(d, x, y, w, h, s, fundo_, fcor=(255, 255, 255), contorno=None):
    f = fonte(int(h * .58))
    while d.textlength(s, font=f) > w - 50 and f.size > 30: f = fonte(f.size - 4)
    d.rounded_rectangle((x + 5, y + 10, x + w + 5, y + h + 10), 30, fill=(0, 0, 0, 120))
    d.rounded_rectangle((x, y, x + w, y + h), 30, fill=fundo_, outline=contorno, width=6 if contorno else 0)
    d.text((x + w / 2, y + h / 2 + 3), s, font=f, fill=fcor, anchor='mm')

def L_pergunta():
    q = cont[0]['pergunta']; ops = [str(o) for o in cont[0]['opcoes']][:4]
    im = fundo(A, B, True, (W * .8, H * .6)); d = ImageDraw.Draw(im, 'RGBA')
    cw = W * .98 - 100 if vertical else W * .64
    cx0, cy0 = (60, 300) if vertical else (50, 140); ch = 560 if vertical else 300
    f, lin, t = ajustar(q.upper(), cw - 70, ch - 40, (120, 104, 92, 80, 70, 60, 52) if vertical else (84, 76, 68, 60, 52, 46, 40), 4)
    ch = int(len(lin) * t * 1.14 + 60)
    d.rounded_rectangle((cx0 + 6, cy0 + 12, cx0 + cw + 6, cy0 + ch + 12), 36, fill=(0, 0, 0, 120)); d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), 36, fill=(255, 255, 255), outline=rgb(cor), width=10)
    for i, l in enumerate(lin): d.text((cx0 + cw / 2, cy0 + 34 + i * t * 1.14), l, font=f, fill=(20, 24, 56), anchor='ma')
    cores = [(220, 38, 38), (37, 99, 235), (22, 163, 74), (234, 138, 6)]
    by = cy0 + ch + (60 if vertical else 24); bh = 150 if vertical else 100; gap = 26 if vertical else 16
    cols = 1 if vertical else 2; bw = cw if vertical else (cw - gap) / 2
    for i, o in enumerate(ops):
        x = cx0 + (i % cols) * (bw + gap); y = by + (i // cols) * (bh + gap)
        d.rounded_rectangle((x, y, x + bw, y + bh), 24, fill=cores[i], outline=(255, 255, 255), width=5)
        d.ellipse((x + 14, y + bh / 2 - bh * .34, x + 14 + bh * .68, y + bh / 2 + bh * .34), fill=(255, 255, 255))
        d.text((x + 14 + bh * .34, y + bh / 2 + 2), 'ABCD'[i], font=fonte(int(bh * .46)), fill=cores[i], anchor='mm')
        fo = fonte(int(bh * .46))
        while d.textlength(o, font=fo) > bw - bh - 40 and fo.size > 24: fo = fonte(fo.size - 3)
        d.text((x + bh * .86 + 10, y + bh / 2 + 2), o, font=fo, fill=(255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 90))
    im = coruja(im, 420 if vertical else 560, None if vertical else int(W - 330 * 1.0 - 20), H - (420 if vertical else 560) - (30 if vertical else 10)) if False else im
    if vertical: im = coruja(im, 560, (W - 400) // 2, H - 600)
    else: im = coruja(im, 560, int(W * .70), H - 570)
    d = ImageDraw.Draw(im, 'RGBA'); txt(d, (W - 20 if not vertical else 60, 60 if not vertical else 70), 'SERÁ QUE VOCÊ SABE?' if br else 'SABES A RESPOSTA?', fonte(46 if not vertical else 60), (255, 255, 255), 'ra' if not vertical else 'la', 8) if False else None
    return etiqueta(im, 50, 36) if not vertical else etiqueta(im, 60, 120)

def L_versus():
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    c1, c2 = A, rgb(cor); c3 = B
    esq = Image.composite(Image.new('RGB', (W, H), c1), Image.new('RGB', (W, H), c3), Image.linear_gradient('L').resize((W, H))).convert('RGBA')
    dir_ = Image.new('RGBA', (W, H), (220, 38, 38, 255))
    im = esq.copy(); m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon([(W * .56, 0), (W, 0), (W, H), (W * .44, H)] if not vertical else [(0, H * .56), (W, H * .44), (W, H), (0, H)], fill=255)
    im.paste(dir_, (0, 0), m); d = ImageDraw.Draw(im, 'RGBA')
    ImageDraw.Draw(im).line([(W * .56, 0), (W * .44, H)] if not vertical else [(0, H * .56), (W, H * .44)], fill=(255, 255, 255), width=14)
    fl = fonte(500 if not vertical else 700)
    if not vertical:
        txt(d, (W * .15, H * .62), 'A', fl, (255, 255, 255), 'mm', 14); txt(d, (W * .85, H * .62), 'B', fl, rgb('#fde047'), 'mm', 14)
    else:
        txt(d, (W * .42, H * .34), 'A', fl, (255, 255, 255), 'mm', 14); txt(d, (W * .42, H * .72), 'B', fl, rgb('#fde047'), 'mm', 14)
    f, lin, t = ajustar(TX, W - 140, 330 if not vertical else 480, (170, 150, 130, 112, 96, 84) if not vertical else (210, 180, 150, 126, 108), 2)
    y = 30 if not vertical else 90
    for i, l in enumerate(lin): txt(d, (W / 2, y), l, f, rgb(cor) if i % 2 == 0 else (255, 255, 255), 'ma', 12); y += int(t * 1.04)
    im = coruja(im, 430 if not vertical else 460, None if not vertical else W - 380, H - 430 if not vertical else int(H * .46) - 230, brilho=False)
    d = ImageDraw.Draw(im, 'RGBA'); faixa(d, (W - (700 if not vertical else 960)) / 2, H - (110 if not vertical else 150) - (24 if not vertical else 70), 700 if not vertical else 960, 110 if not vertical else 150, 'QUAL É A CERTA?' if br else 'QUAL É A CERTA?', (15, 23, 42), (255, 255, 255), rgb(cor))
    return im

def L_numero():
    m = re.match(r'(\d+)\s+(.+)', TX); num, resto = m.group(1), m.group(2)
    im = fundo(A, B, True, (W * .4, H * .45)); d = ImageDraw.Draw(im, 'RGBA')
    fn = fonte((900 if len(num) < 3 else 700) if vertical else (560 if len(num) < 3 else 420))
    h = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(h).ellipse((W * .02, H * .1, W * .78 if not vertical else W * .98, H * .8), fill=rgb(cor) + (60,)); im = Image.alpha_composite(im, h.filter(ImageFilter.GaussianBlur(60))); d = ImageDraw.Draw(im, 'RGBA')
    pos = (W * .5, H * .36) if vertical else (W * .36, H * .47)
    txt(d, pos, num, fn, rgb(cor), 'mm', 22, (60, 20, 6))
    fr = fonte(150 if vertical else 96)
    while d.textlength(resto, font=fr) > (W - 80 if vertical else W * .62) and fr.size > 40: fr = fonte(fr.size - 4)
    ry = H * .62 if vertical else H * .8
    d.rounded_rectangle((60 if vertical else 40, ry - fr.size * .75, W - 60 if vertical else W * .72, ry + fr.size * .75), 30, fill=(15, 23, 42, 235), outline=(255, 255, 255), width=6)
    d.text(((W / 2) if vertical else W * .36 + 0, ry + 4), resto, font=fr, fill=(255, 255, 255), anchor='mm')
    im = coruja(im, 560 if vertical else 600, None if vertical else int(W - 600 * .78 - 10), H - (560 if vertical else 600) - (20 if vertical else 0))
    return etiqueta(im)

def L_relogio():
    t0 = str(cont[0].get('tempo', 5)) if cont else '5'
    m = re.match(r'(\d+)\s*SEGUNDOS?', TX); t0 = m.group(1) if m else t0
    im = fundo(A, B, False, (W * .3, H * .5)); d = ImageDraw.Draw(im, 'RGBA')
    r = 360 if vertical else 215; cx, cy = (W / 2, 640) if vertical else (270, H * .52)
    d.ellipse((cx - r - 24, cy - r - 24 + 12, cx + r + 24, cy + r + 24 + 12), fill=(0, 0, 0, 120)); d.ellipse((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), fill=(12, 18, 40))
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, 190, fill=rgb(cor), width=58); d.arc((cx - r, cy - r, cx + r, cy + r), 190, 270, fill=(220, 38, 38), width=58)
    txt(d, (cx, cy - 15), t0, fonte(620 if vertical else 330), (255, 255, 255), 'mm', 14); d.text((cx, cy + (r * .62)), 'SEG', font=fonte(86 if vertical else 60), fill=rgb(cor), anchor='mm')
    resto = re.sub(r'^\d+\s*SEGUNDOS?\.?\s*', '', TX) or TX
    area = W - 120 if vertical else W - 600
    f, lin, t = ajustar(TX if not m else (resto if resto != TX else TX), area, 560 if vertical else 360, (180, 150, 130, 112, 96, 84) if vertical else (150, 130, 112, 96, 84, 72, 60), 3)
    x0 = W / 2 if vertical else 560; y = 1120 if vertical else H * .2
    for i, l in enumerate(lin): txt(d, (x0, y), l, f, rgb(cor) if i % 2 == 0 else (255, 255, 255), 'ma' if vertical else 'la', 11); y += int(t * 1.04)
    im = coruja(im, 360 if vertical else 330, W - 400 if vertical else W - 330, 20 if vertical else H - 340)
    return im if vertical else etiqueta(im, 600, 36, 40)

def L_foto():
    f_ = capa.get('imagem'); p = os.path.join(R, f_) if f_ else ''
    ft = Image.open(p).convert('RGB'); e = max(W / ft.width, H / ft.height); ft = ft.resize((round(ft.width * e), round(ft.height * e)), Image.LANCZOS)
    l, t = (ft.width - W) // 2, (ft.height - H) // 2; im = ft.crop((l, t, l + W, t + H)).convert('RGBA')
    g = Image.linear_gradient('L').resize((W, H)); sombra = Image.new('RGBA', (W, H), (4, 8, 22, 255)); sombra.putalpha(g.point(lambda v: int(min(235, v * 1.05)) if v > 60 else 0))
    im = Image.alpha_composite(im, sombra); d = ImageDraw.Draw(im, 'RGBA')
    f, lin, tm = ajustar(TX, W - 100 if vertical else int(W * .8), 700 if vertical else 320, (230, 200, 170, 144, 120) if vertical else (150, 132, 116, 100, 88, 76), 3)
    y = H - len(lin) * int(tm * 1.04) - (160 if vertical else 40)
    for i, l in enumerate(lin): txt(d, (W / 2 if vertical else 50, y), l, f, rgb(cor) if i == 0 else (255, 255, 255), 'ma' if vertical else 'la', 12); y += int(tm * 1.04)
    im = coruja(im, 470 if vertical else 420, W - 400 if vertical else W - 330, 40 if vertical else 40)
    return etiqueta(im, 60, 120) if vertical else etiqueta(im, 50, 36)

def L_diagonal():
    im = fundo(A, B, True, (W * .5, H * .5)); d = ImageDraw.Draw(im, 'RGBA')
    f, lin, t = ajustar(TX, int(W * (.92 if vertical else .78)), 520 if vertical else 300, (210, 180, 150, 126, 108) if vertical else (150, 132, 116, 100, 88, 76), 3)
    bh = int(len(lin) * t * 1.06 + 90); bw = int(W * 1.5)
    ban = Image.new('RGBA', (bw, bh + 60), (0, 0, 0, 0)); bd = ImageDraw.Draw(ban)
    bd.rectangle((0, 30, bw, 30 + bh), fill=rgb(cor)); bd.rectangle((0, 8, bw, 24), fill=(255, 255, 255)); bd.rectangle((0, 36 + bh, bw, 52 + bh), fill=(255, 255, 255))
    for i, l in enumerate(lin): bd.text((bw / 2 - (0 if vertical else 110), 30 + 40 + i * t * 1.06), l, font=f, fill=(20, 12, 50), anchor='ma', stroke_width=3, stroke_fill=(255, 255, 255))
    ban = ban.rotate(7 if not vertical else 6, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', ban.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (8, 14), ban.split()[3])
    px, py = (W - ban.width) // 2, int(H * (.2 if not vertical else .22))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (px, py)) if px >= 0 else None
    im.paste(ban, (px, py), ban)
    im = coruja(im, 700 if vertical else 330, W // 2 - 280 if vertical else W - 290, H - (520 if vertical else 330))
    d = ImageDraw.Draw(im, 'RGBA'); desafio = 'QUANTAS VOCÊ ACERTA?' if br else 'QUANTAS ACERTAS?'
    faixa(d, 50, H - 130 if not vertical else H - 230, 640 if not vertical else 980, 100 if not vertical else 150, desafio, (220, 38, 38), (255, 255, 255), (255, 255, 255))
    return etiqueta(im)

def elegiveis():
    e = ['classico', 'versus', 'relogio', 'diagonal']
    if re.match(r'\d+\s+\D', TX): e.append('numero')
    if cont and cont[0].get('pergunta') and cont[0].get('opcoes') and len(cont[0]['opcoes']) >= 2: e.append('pergunta')
    if capa.get('imagem') and os.path.exists(os.path.join(R, capa['imagem'])): e.append('foto')
    return e
FN = {'pergunta': L_pergunta, 'versus': L_versus, 'numero': L_numero, 'relogio': L_relogio, 'foto': L_foto, 'diagonal': L_diagonal}
ordem = ['classico', 'pergunta', 'versus', 'numero', 'relogio', 'foto', 'diagonal']
esc = capa.get('layout') or os.environ.get('LAYOUT')
if not esc:
    el = [x for x in ordem if x in elegiveis()]; n = int(re.sub(r'\D', '', video_id) or 0); esc = el[n % len(el)]
if esc == 'classico':
    sys.exit(subprocess.call([sys.executable, os.path.join(R, 'scripts', 'miniatura_classico.py'), sys.argv[1], saida]))
im = FN[esc]()
im.convert('RGB').save(saida, quality=92, optimize=True)
print('miniatura ->', saida, esc, '%dx%d' % (W, H), round(os.path.getsize(saida) / 1024), 'KB')

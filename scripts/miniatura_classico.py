#!/usr/bin/env python3
"""Miniatura para o YouTube (so Pillow, ~1 s, sem marca de agua).
Uso: python3 scripts/miniatura.py data/quiz_0XX.json [saida.jpg]
 - videos 16:9 (longos)  -> 1280x720
 - videos 9:16 (shorts)  -> 1080x1920
Sai sempre em JPG (<2 MB, limite do YouTube) em output/miniaturas/<video_id>.jpg
Letras GRANDES e legiveis em ecra pequeno: texto da capa (capa.texto) em amarelo com contorno grosso,
etiqueta 'QUIZ . TEMA', pergunta de desafio em faixa vermelha e a Corujinha grande com brilho."""
import json, os, random, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(sys.argv[1])); video_id = V['video_id']
vertical = '9:16' in str(V.get('formato', ''))
W, H = (1080, 1920) if vertical else (1280, 720)
saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'output', 'miniaturas', video_id + '.jpg')
os.makedirs(os.path.dirname(saida) or '.', exist_ok=True)
capa = V.get('capa', {}); cor = capa.get('cor', '#facc15'); pal = V.get('paleta', {}); br = V.get('lingua_ecra') == 'pt-BR'
random.seed(video_id)
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def fonte(t): return ImageFont.truetype(os.path.join(R, 'assets', 'fontes', 'inter-900.ttf'), t)

# 1) fundo: degrade forte da paleta do tema + raios de luz + bokeh (a foto do tema, se existir, fica desfocada por baixo)
A, B = rgb(pal.get('a', '#2e1065')), rgb(pal.get('b', '#6d28d9'))
g = Image.linear_gradient('L').rotate(0 if vertical else 90).resize((W, H))
bg = Image.composite(Image.new('RGB', (W, H), A), Image.new('RGB', (W, H), B), g).convert('RGBA')
foto = capa.get('imagem')
if foto and os.path.exists(os.path.join(R, foto)):
    f = Image.open(os.path.join(R, foto)).convert('RGB'); e = max(W / f.width, H / f.height)
    f = f.resize((round(f.width * e), round(f.height * e)), Image.LANCZOS)
    l, t = (f.width - W) // 2, (f.height - H) // 2
    f = f.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(7)).convert('RGBA'); f.putalpha(70)
    bg = Image.alpha_composite(bg, f)
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
cx0, cy0 = (W * .5, H * .62) if vertical else (W * .79, H * .55)
for k in range(14):  # raios que saem de tras da Corujinha
    import math; a = k * math.pi / 7; r = max(W, H)
    d.polygon([(cx0, cy0), (cx0 + r * math.cos(a), cy0 + r * math.sin(a)), (cx0 + r * math.cos(a + .17), cy0 + r * math.sin(a + .17))], fill=(255, 255, 255, 26))
for _ in range(18):
    x, y, r = random.randint(0, W), random.randint(0, H), random.randint(30, 120)
    d.ellipse((x - r, y - r, x + r, y + r), fill=B + (random.randint(35, 80),))
bg = Image.alpha_composite(bg, lay.filter(ImageFilter.GaussianBlur(10)))
vig = Image.new('L', (W, H), 0); ImageDraw.Draw(vig).ellipse((-W * .25, -H * .25, W * 1.25, H * 1.25), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(120))
im = Image.composite(bg, Image.new('RGBA', (W, H), (4, 8, 22, 255)), vig)

# 2) Corujinha grande com brilho e sombra
c = Image.open(os.path.join(R, 'assets', 'marca', 'corujinha3d.png')).convert('RGBA')
alt = 620 if vertical else 690
c = c.resize((round(c.width * alt / c.height), alt), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 70, 2))
ox, oy = (int((W - c.width) / 2), H - alt - 250) if vertical else (int(W - c.width - 30), H - alt + 10)
halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse((ox - 60, oy + 20, ox + c.width + 60, oy + alt), fill=rgb(cor) + (110,))
im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(55)))
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (ox + 12, oy + 22), c.split()[3])
im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(c, (ox, oy))

# 3) texto: tudo com contorno grosso + sombra
d = ImageDraw.Draw(im, 'RGBA')
def texto(xy, s, f, fill, anchor='la', sw=10):
    d.text((xy[0] + 5, xy[1] + 9), s, font=f, fill=(0, 0, 0, 150), anchor=anchor, stroke_width=sw + 3, stroke_fill=(0, 0, 0, 150))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(18, 10, 40))
def quebrar(s, f, larg):
    pal_, lin, cur = s.split(), [], ''
    for p in pal_:
        t = (cur + ' ' + p).strip()
        if d.textlength(t, font=f) <= larg or not cur: cur = t
        else: lin.append(cur); cur = p
    lin.append(cur); return lin
tema = str(V.get('tema', '')).upper(); tx = re.sub(r'<[^>]+>', '', capa.get('texto', V.get('titulo', ''))).upper()
desafio = ('QUANTAS VOCÊ ACERTA?' if br else 'QUANTAS ACERTAS?')
if 'ACERTA' in tx: desafio = ('SERÁ QUE VOCÊ CONSEGUE?' if br else 'SERÁ QUE CONSEGUES?')
area = (W - 100) if vertical else int(W * .60)
x0 = W // 2 if vertical else 50; anc = 'ma' if vertical else 'la'
# etiqueta do tema
f = fonte(54 if not vertical else 66); et = 'QUIZ · ' + tema; w = d.textlength(et, font=f) + 70; y = 60 if not vertical else 130
ex = (W - w) / 2 if vertical else 50
d.rounded_rectangle((ex + 4, y + 8, ex + w + 4, y + 98), 45, fill=(0, 0, 0, 110)); d.rounded_rectangle((ex, y, ex + w, y + 90), 45, fill=rgb(cor))
d.text((ex + w / 2, y + 45), et, font=f, fill=(27, 37, 64), anchor='mm')
# titulo gigante: o maior tamanho que cabe em ate 3 linhas
for tam in ((250, 220, 190, 165, 145, 125) if vertical else (210, 185, 165, 145, 128, 112, 98)):
    f = fonte(tam); lin = quebrar(tx, f, area)
    if len(lin) <= 3 and max(d.textlength(l, font=f) for l in lin) <= area: break
y = (330 if vertical else 190)
for i, l in enumerate(lin):
    texto((x0, y), l, f, rgb(cor) if i % 2 == 0 else (255, 255, 255), anc, 12); y += int(tam * 1.04)
# faixa vermelha com o desafio (leitura rapida)
tam2 = 88 if vertical else 70
while True:
    f2 = fonte(tam2); w2 = d.textlength(desafio, font=f2) + 80
    if w2 <= (W - 80 if vertical else W * .62) or tam2 <= 40: break
    tam2 -= 4
h2 = 150 if vertical else 118
yb = (H - h2 - 80) if vertical else max(y + 18, H - h2 - 60)
xb = (W - w2) / 2 if vertical else 50
d.rounded_rectangle((xb + 5, yb + 10, xb + w2 + 5, yb + h2 + 10), 30, fill=(0, 0, 0, 120))
d.rounded_rectangle((xb, yb, xb + w2, yb + h2), 30, fill=(220, 38, 38), outline=(255, 255, 255), width=6)
d.text((xb + w2 / 2, yb + h2 / 2 + 3), desafio, font=f2, fill=(255, 255, 255), anchor='mm')

im.convert('RGB').save(saida, quality=92, optimize=True)
print('miniatura ->', saida, '%dx%d' % (W, H), round(os.path.getsize(saida) / 1024), 'KB')

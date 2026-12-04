#!/usr/bin/env python3
"""Capa automatica 1080x1920 (so Pillow, sem navegador, ~1 s). Sem marca de agua.
Uso: python3 scripts/capa.py data/quiz_0XX.json [saida.png]  -> output/capas/<video_id>.png
Usa: capa.texto, capa.cor, capa.imagem (opcional), tema, paleta (opcional), lingua_ecra, e o Corujinha 3D (assets/marca/corujinha3d.png)."""
import json, os, random, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(sys.argv[1])); W, H = 1080, 1920
saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'output', 'capas', V['video_id'] + '.png')
os.makedirs(os.path.dirname(saida), exist_ok=True)
capa = V.get('capa', {}); cor = capa.get('cor', '#facc15'); pal = V.get('paleta', {})
def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def fonte(p, t): return ImageFont.truetype(os.path.join(R, 'assets', 'fontes', 'inter-%d.ttf' % p), t)
random.seed(V['video_id'])

# 1) fundo: imagem do tema (cortada ao centro) ou degrade da paleta + bokeh
img = capa.get('imagem')
if img and os.path.exists(os.path.join(R, img)):
    bg = Image.open(os.path.join(R, img)).convert('RGB'); e = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * e), round(bg.height * e)), Image.LANCZOS)
    l, t = (bg.width - W) // 2, (bg.height - H) // 2; bg = bg.crop((l, t, l + W, t + H))
else:
    a, b = rgb(pal.get('a', '#2e1065')), rgb(pal.get('b', '#6d28d9'))
    bg = Image.new('RGB', (W, H)); px = bg.load()
    g = Image.linear_gradient('L').resize((W, H)); bg = Image.composite(Image.new('RGB', (W, H), a), Image.new('RGB', (W, H), b), g)
    bk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(bk)
    for _ in range(26):
        x, y, r = random.randint(0, W), random.randint(0, H), random.randint(40, 190)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(pal.get('b', '#a78bfa')) + (random.randint(30, 70),))
    bg = Image.alpha_composite(bg.convert('RGBA'), bk.filter(ImageFilter.GaussianBlur(28))).convert('RGB')
# escurece em cima e em baixo para o texto ler bem
ov = Image.new('L', (W, H)); od = ImageDraw.Draw(ov)
for y in range(H):
    t = y / H; od.line((0, y, W, y), fill=int(150 * max(0, 1 - t / .35) + 215 * max(0, (t - .55) / .45)))
bg = Image.composite(Image.new('RGB', (W, H), (8, 12, 28)), bg, ov)
im = bg.convert('RGBA')

# 2) etiqueta "QUIZ · TEMA"
d = ImageDraw.Draw(im, 'RGBA'); f = fonte(800, 46); tx = 'QUIZ · ' + str(V.get('tema', '')).upper()
w = d.textlength(tx, font=f) + 2 * 40; x0 = (W - w) / 2
d.rounded_rectangle((x0 + 0, 292 + 10, x0 + w, 292 + 100 + 10), 50, fill=(0, 0, 0, 90))
d.rounded_rectangle((x0, 292, x0 + w, 292 + 100), 50, fill=rgb(cor))
d.text((W / 2, 342), tx, font=f, fill=(27, 37, 64), anchor='mm')

# 3) titulo grande, quebrado em linhas que cabem, com contorno e sombra
texto = re.sub(r'<[^>]+>', '', capa.get('texto', V.get('titulo', ''))).upper(); pal_ = texto.split()
def quebrar(tam):
    f = fonte(900, tam); linhas, cur = [], ''
    for p in pal_:
        t = (cur + ' ' + p).strip()
        if d.textlength(t, font=f) <= W - 120 or not cur: cur = t
        else: linhas.append(cur); cur = p
    linhas.append(cur); return f, linhas
for tam in (170, 150, 130, 112, 96):
    f, linhas = quebrar(tam)
    if len(linhas) <= 3 and max(d.textlength(l, font=f) for l in linhas) <= W - 100: break
y = 500; lh = int(tam * 1.06)
for l in linhas:
    d.text((W / 2 + 0, y + 12), l, font=f, fill=(0, 0, 0, 120), anchor='mt', stroke_width=10, stroke_fill=(0, 0, 0, 120))
    d.text((W / 2, y), l, font=f, fill=rgb(cor), anchor='mt', stroke_width=7, stroke_fill=(20, 12, 40)); y += lh

# 4) Corujinha grande em baixo, com brilho e sombra
c = Image.open(os.path.join(R, 'assets', 'marca', 'corujinha3d.png')).convert('RGBA')
alt = 700; c = c.resize((round(c.width * alt / c.height), alt), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 60, 2))
cx, cy = (W - c.width) // 2, 960
halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse((cx - 90, cy + 40, cx + c.width + 90, cy + c.height + 20), fill=rgb(cor) + (70,))
im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(60)))
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (cx + 14, cy + 26), c.split()[3])
im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(22))); im.alpha_composite(c, (cx, cy))

# 5) frase de baixo (dentro da zona segura)
d = ImageDraw.Draw(im, 'RGBA'); f = fonte(900, 52)
a1 = ('Você tem ' if V.get('lingua_ecra') == 'pt-BR' else 'Tens '); a2 = '5 segundos'; a3 = ' por pergunta!'
tot = d.textlength(a1 + a2 + a3, font=f); x = (W - tot) / 2; yy = max(y + 70, 880)
for s, col in ((a1, (255, 255, 255)), (a2, rgb(cor)), (a3, (255, 255, 255))):
    d.text((x, yy), s, font=f, fill=(0, 0, 0, 150), anchor='lm', stroke_width=6, stroke_fill=(0, 0, 0, 150))
    d.text((x, yy), s, font=f, fill=col, anchor='lm'); x += d.textlength(s, font=f)
im.convert('RGB').save(saida, quality=95); print('capa ->', saida)

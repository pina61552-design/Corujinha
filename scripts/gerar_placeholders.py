#!/usr/bin/env python3
"""Cria imagens de TESTE (placeholders) para todos os caminhos 'assets/...png' dos JSON de exemplo,
só para os templates poderem ser testados. NÃO apaga imagens que já existam.
As imagens reais (animais realistas, bandeiras, logótipos...) substituem estes ficheiros com o mesmo nome."""
import json, glob, pathlib, random
from PIL import Image, ImageDraw, ImageFont
raiz = pathlib.Path(__file__).resolve().parent.parent
try: fonte = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 56)
except Exception: fonte = ImageFont.load_default()
def caminhos(o, out):
    if isinstance(o, str) and o.endswith('.png'): out.add(o)
    elif isinstance(o, list): [caminhos(x, out) for x in o]
    elif isinstance(o, dict): [caminhos(x, out) for x in o.values()]
out = set()
for f in glob.glob(str(raiz / 'data' / '*_exemplo.json')):
    v = json.load(open(f, encoding='utf-8')); caminhos(v['conteudo'], out)
    if v.get('imagem_tema'): out.add(v['imagem_tema'])
cores = ['#3B82F6', '#F97316', '#22C55E', '#EC4899', '#A855F7', '#14B8A6']
for p in sorted(out):
    dest = raiz / p
    if dest.exists(): continue
    dest.parent.mkdir(parents=True, exist_ok=True)
    nome = dest.stem.replace('_', ' ')
    rnd = random.Random(nome); cor = rnd.choice(cores)
    if 'bandeiras' in p: W, H = 900, 600
    elif 'sombras' in p: W, H = 800, 800
    else: W, H = 1000, 800
    if 'sombra' in dest.stem:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((120, 200, 680, 640), fill=(0, 0, 0, 255)); d.rectangle((250, 560, 330, 740), fill=(0, 0, 0, 255)); d.rectangle((470, 560, 550, 740), fill=(0, 0, 0, 255))
    else:
        branco = 'logos' in p
        im = Image.new('RGBA', (W, H), (255, 255, 255, 255) if (branco or 'erro' in p) else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if 'bandeiras' in p or 'erro' in p or 'zoom' in p or 'verdade' in p or 'temas' in p or 'capas' in p:
            d.rectangle((0, 0, W, H), fill=cor)
            for k in range(12): x0, y0 = rnd.randint(0, W - 300), rnd.randint(0, H - 300); d.ellipse((x0, y0, x0 + rnd.randint(150, 300), y0 + rnd.randint(150, 300)), outline=(255, 255, 255, 120), width=14)
        else:
            d.ellipse((120, 100, W - 120, H - 100), fill=cor)
        d.text((W // 2, H // 2), 'TESTE\n' + nome, fill='white' if not branco else cor, font=fonte, anchor='mm', align='center')
        if 'erro' in p: d.ellipse((int(W * .8) - 70, int(H * .75) - 70, int(W * .8) + 70, int(H * .75) + 70), fill='#FACC15')
    im.save(dest); print('placeholder', p)

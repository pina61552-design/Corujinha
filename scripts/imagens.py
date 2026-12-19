#!/usr/bin/env python3
"""Gera de graca as imagens que faltam (Pollinations, sem chave) e escreve o JSON atualizado.
Uso: python3 scripts/imagens.py data/quiz_0XX.json
Campos do JSON: em cada item de 'conteudo' pode haver "imagem_prompt" (texto em ingles) e "imagem" (ficheiro).
Se "imagem" ja existe no disco, nao gera. No topo: "imagem_fundo_prompt" -> "imagem_fundo".
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = sys.argv[1]; V = json.load(open(F)); VID = V['video_id']; mudou = False
# modelos com caixa de imagem larga no ecra vertical (sombra 5, zoom 6, logotipo 9): imagem em paisagem (1,75:1), enche a caixa sem ficar pequena
_pais = V.get('modelo') in (1, 2, 3, 4, 5, 6, 9, 13) and '9:16' in (V.get('formato') or ['9:16'])
LARG, ALT = int(os.environ.get('IMG_L', 1792 if _pais else 1152)), int(os.environ.get('IMG_A', 1024 if _pais else 2048))
os.makedirs(os.path.join(RAIZ, 'assets', 'geradas'), exist_ok=True)

def gerar(prompt, destino, seed):
    url = 'https://image.pollinations.ai/prompt/%s?width=%d&height=%d&nologo=true&model=flux&seed=%d' % (
        urllib.parse.quote(prompt), LARG, ALT, seed)
    for t in range(int(os.environ.get('IMG_TENTATIVAS', 6))):
        try:
            req = urllib.request.Request(url, headers=dict({'User-Agent': 'Mozilla/5.0 quizfactory'}, **({'Authorization': 'Bearer ' + os.environ['POLLINATIONS_KEY']} if os.environ.get('POLLINATIONS_KEY') else {})))
            dados = urllib.request.urlopen(req, timeout=120).read()
            if len(dados) > 20000 and dados[:2] in (b'\xff\xd8', b'\x89P'):
                open(os.path.join(RAIZ, destino), 'wb').write(dados); print('imagem ok', destino, len(dados)); return True
            print('resposta estranha', len(dados), dados[:200])
        except urllib.error.HTTPError as e:
            print('tentativa', t + 1, 'HTTP', e.code, e.read()[:300])
        except Exception as e:
            print('tentativa', t + 1, 'falhou:', e)
        time.sleep(50)
    return False


# ---------- AI Horde (gratis, sem conta: chave publica 0000000000) ----------
import base64, io
def horde(prompt, destino, seed):
    base = 'https://aihorde.net/api/v2'
    cab = {'apikey': os.environ.get('HORDE_KEY', '0000000000'), 'Client-Agent': 'quizfactory:1.0:corujinha', 'Content-Type': 'application/json', 'Accept': 'application/json', 'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}
    def pedir(url, corpo=None, metodo='GET'):
        req = urllib.request.Request(url, data=json.dumps(corpo).encode() if corpo is not None else None, headers=cab, method=metodo)
        return json.loads(urllib.request.urlopen(req, timeout=60).read())
    try:
        ativos = {m['name'] for m in pedir(base + '/status/models?type=image&min_count=1')}
    except Exception as e:
        print('horde: lista de modelos falhou', e); ativos = set()
    prefer = ['AlbedoBase XL (SDXL)', 'Deliberate', 'Realistic Vision', 'Dreamshaper', 'stable_diffusion']
    modelos = [m for m in prefer if m in ativos] or None
    print('horde modelos:', modelos)
    for (w, h, pp) in ((640, 1152, True), (576, 1024, True), (576, 1024, False), (512, 896, False)):
        corpo = {'prompt': prompt + ' ### text, watermark, logo, deformed, blurry, bad anatomy, extra limbs, cartoon',
                 'params': {'width': w, 'height': h, 'steps': 28, 'n': 1, 'cfg_scale': 6, 'sampler_name': 'k_euler_a',
                            'seed': str(seed), 'karras': True, 'post_processing': ['RealESRGAN_x2plus'] if pp else []},
                 'nsfw': False, 'censor_nsfw': True, 'r2': True, 'slow_workers': True}
        if modelos: corpo['models'] = modelos
        try:
            r = pedir(base + '/generate/async', corpo, 'POST'); break
        except urllib.error.HTTPError as e:
            print('horde pedido recusado', w, h, pp, e.code, e.read()[:300]); r = None
    if not r or 'id' not in r: return False
    gid = r['id']; print('horde id', gid)
    for _ in range(120):   # ate 20 min
        time.sleep(10)
        try: c = pedir(base + '/generate/check/' + gid)
        except Exception as e: print('check falhou', e); continue
        if c.get('faulted'): print('horde faulted'); return False
        if c.get('done'): break
        print('horde fila', c.get('queue_position'), 'espera', c.get('wait_time'))
    else: return False
    st = pedir(base + '/generate/status/' + gid); g = (st.get('generations') or [None])[0]
    if not g: return False
    img = g['img']
    dados = urllib.request.urlopen(urllib.request.Request(img, headers={'User-Agent': 'quizfactory'}), timeout=120).read() if img.startswith('http') else base64.b64decode(img)
    from PIL import Image
    im = Image.open(io.BytesIO(dados)).convert('RGB'); print('horde imagem', im.size, 'modelo', g.get('model'))
    if im.size != (LARG, ALT): im = im.resize((LARG, ALT), Image.LANCZOS)
    im.save(os.path.join(RAIZ, destino), 'JPEG', quality=92); return True

def local(prompt, destino, seed):
    # 1a opcao: FLUX.2 Klein no proprio GitHub (sem marca de agua, sem chave, sem fila)
    if not os.path.exists(os.path.join(RAIZ, '.sd', 'sd-cli')): return False
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(RAIZ, 'scripts', 'imagem_local.py'), prompt, os.path.join(RAIZ, destino), '%dx%d' % (LARG, ALT), str(seed)])
    return r.returncode == 0 and os.path.exists(os.path.join(RAIZ, destino))

pedidos = []
for n, it in enumerate(V.get('conteudo', [])):
    if it.get('imagem_prompt') and not (it.get('imagem') and os.path.exists(os.path.join(RAIZ, it['imagem']))):
        pedidos.append((it, 'imagem', it['imagem_prompt'], 'assets/geradas/%s_%d.jpg' % (VID, n + 1), n + 1))
if V.get('imagem_fundo_prompt') and not (V.get('imagem_fundo') and os.path.exists(os.path.join(RAIZ, V['imagem_fundo']))):
    pedidos.append((V, 'imagem_fundo', V['imagem_fundo_prompt'], 'assets/geradas/%s_fundo.jpg' % VID, 99))
if not pedidos: print('nada a gerar'); sys.exit(0)
for i, (obj, campo, prompt, destino, seed) in enumerate(pedidos):
    if i and os.environ.get('POLLINATIONS_KEY'): time.sleep(50)
    ok = local(prompt, destino, seed)
    if ok: obj[campo] = destino; mudou = True; continue
    if os.environ.get('POLLINATIONS_KEY'): ok = gerar(prompt, destino, seed)
    if not ok: ok = horde(prompt, destino, seed)
    if not ok and not os.environ.get('POLLINATIONS_KEY'): ok = gerar(prompt, destino, seed)
    if ok:
        import subprocess   # melhora (amplia, nitidez, grao) antes de usar no video
        r = subprocess.run([sys.executable, os.path.join(RAIZ, 'scripts', 'melhorar_imagem.py'), os.path.join(RAIZ, destino), os.path.join(RAIZ, destino), '%dx%d' % (LARG, ALT)], capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip()[-200:])
        obj[campo] = destino; mudou = True
    else: print('FALHOU:', destino); sys.exit(1)
if mudou: json.dump(V, open(F, 'w'), ensure_ascii=False, indent=1)

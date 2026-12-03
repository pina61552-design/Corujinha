#!/usr/bin/env python3
"""Gera de graca as imagens que faltam (Pollinations, sem chave) e escreve o JSON atualizado.
Uso: python3 scripts/imagens.py data/quiz_0XX.json
Campos do JSON: em cada item de 'conteudo' pode haver "imagem_prompt" (texto em ingles) e "imagem" (ficheiro).
Se "imagem" ja existe no disco, nao gera. No topo: "imagem_fundo_prompt" -> "imagem_fundo".
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = sys.argv[1]; V = json.load(open(F)); VID = V['video_id']; mudou = False
LARG, ALT = int(os.environ.get('IMG_L', 1152)), int(os.environ.get('IMG_A', 2048))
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

pedidos = []
for n, it in enumerate(V.get('conteudo', [])):
    if it.get('imagem_prompt') and not (it.get('imagem') and os.path.exists(os.path.join(RAIZ, it['imagem']))):
        pedidos.append((it, 'imagem', it['imagem_prompt'], 'assets/geradas/%s_%d.jpg' % (VID, n + 1), n + 1))
if V.get('imagem_fundo_prompt') and not (V.get('imagem_fundo') and os.path.exists(os.path.join(RAIZ, V['imagem_fundo']))):
    pedidos.append((V, 'imagem_fundo', V['imagem_fundo_prompt'], 'assets/geradas/%s_fundo.jpg' % VID, 99))
if not pedidos: print('nada a gerar'); sys.exit(0)
for i, (obj, campo, prompt, destino, seed) in enumerate(pedidos):
    if i: time.sleep(50)   # limite anonimo atual: 1 imagem a cada 45 s por IP
    if gerar(prompt, destino, seed): obj[campo] = destino; mudou = True
    else: print('FALHOU:', destino); sys.exit(1)
if mudou: json.dump(V, open(F, 'w'), ensure_ascii=False, indent=1)

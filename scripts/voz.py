#!/usr/bin/env python3
"""Gera a voz (Kokoro pm_alex, pt-BR) e as marcas de um video quiz.
Uso: python3 scripts/voz.py data/quiz_016.json
Escreve: data/<video_id>.marcas.json  e  out/voz.wav
Shorts (categoria 'short'): ajusta a velocidade e o fecho para dar exatamente duracao_alvo_s (60,0 s).
Outros videos: duracao natural (fecho = fala + 2 s).
"""
import json, sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from pedalboard import Pedalboard, HighpassFilter, Compressor, Gain, Reverb, Limiter, PeakFilter, LowShelfFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(sys.argv[1]))
VID = V['video_id']; SR = 24000
k = Kokoro(os.path.join(RAIZ, 'rig', 'kokoro.onnx'), os.path.join(RAIZ, 'rig', 'voices.bin'))
LETRAS = 'ABCD'

def clip(txt, speed):
    s, sr = k.create(txt, voice='pm_alex', speed=speed, lang='pt-br'); s = np.asarray(s, np.float32)
    idx = np.where(np.abs(s) > 0.012)[0]
    a = max(0, idx[0] - int(.03 * sr)); b = min(len(s), idx[-1] + int(.06 * sr)); s = s[a:b]
    n = int(.01 * sr); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n)
    return s

HOOK = V['gancho_fala']; CONC = V['conclusao_fala']
LEAD, TAILQ, REV, GAPQ, GAPO = 0.12, 0.30, 1700, 0.12, 0.08
curto = V.get('categoria') == 'short'
ALVO = int(round(V.get('duracao_alvo_s', 60) * 1000))

def montar(speed):
    h = clip(HOOK, speed); c = clip(CONC, speed); its = []
    for it in V['conteudo']:
        q = clip(it['pergunta_fala'], speed)
        ops = [clip('%s, %s.' % (LETRAS[i], o), speed) for i, o in enumerate(it['opcoes'])]
        kx = LETRAS.index(it['correta'])
        r = clip('É a %s, %s!' % (it['correta'], it['opcoes'][kx]), speed)
        pos = LEAD + len(q) / SR + GAPQ; offs = []
        for o in ops:
            offs.append(pos); pos += len(o) / SR + GAPO
        its.append(dict(q=q, ops=ops, r=r, offs=offs, leit=round((pos - GAPO + TAILQ) * 1000),
                        cont=int(it.get('tempo', 5)) * 1000))
    return h, c, its

velocidades = (1.0, 1.04, 1.08, 1.12, 1.16) if curto else (1.0,)
for speed in velocidades:
    h, c, its = montar(speed)
    ab = round((len(h) / SR + 0.30) * 1000); fin_min = round((len(c) / SR + 0.15 + 0.35) * 1000)
    corpo = ab + sum(i['leit'] + i['cont'] + REV for i in its)
    tot = corpo + fin_min
    print('velocidade', speed, 'total minimo', tot)
    if not curto or tot <= ALVO: break
fin = (ALVO - corpo) if curto else fin_min + 1500
if curto and fin < fin_min:
    print('AVISO: nao cabe em %d ms (faltam %d ms). Encurta as falas.' % (ALVO, fin_min - fin)); fin = fin_min
total = corpo + fin

buf = np.zeros(int(total / 1000 * SR) + SR, np.float32)
def put(x, at):
    i = int(at * SR); buf[i:i + len(x)] += x[:len(buf) - i]
put(h, 0.05); pos = ab / 1000; marcas = {'itens': []}
for it in its:
    put(it['q'], pos + LEAD)
    for o, off in zip(it['ops'], it['offs']): put(o, pos + off)
    marcas['itens'].append({'leitura_ms': it['leit'], 'revelacao_ms': REV,
                            'opcoes_ms': [max(0, round((off - 0.06) * 1000)) for off in it['offs']]})
    pos += it['leit'] / 1000 + it['cont'] / 1000; put(it['r'], pos + 0.08); pos += REV / 1000
put(c, pos + 0.15)
marcas['abertura_ms'] = ab; marcas['final_ms'] = fin
buf = buf[:int(total / 1000 * SR)]
os.makedirs(os.path.join(RAIZ, 'data'), exist_ok=True); os.makedirs(os.path.join(RAIZ, 'out'), exist_ok=True)
json.dump(marcas, open(os.path.join(RAIZ, 'data', VID + '.marcas.json'), 'w'), indent=1)
board = Pedalboard([HighpassFilter(85), LowShelfFilter(180, gain_db=2.0), PeakFilter(3200, gain_db=2.5, q=0.9),
                    Compressor(threshold_db=-21, ratio=3.2, attack_ms=6, release_ms=90), Gain(3),
                    Reverb(room_size=0.07, damping=0.6, wet_level=0.05, dry_level=0.95), Limiter(threshold_db=-1.0)])
out = board(buf.reshape(1, -1), SR)[0]
sf.write(os.path.join(RAIZ, 'out', 'voz.wav'), out, SR)
print('voz gravada %.3f s (velocidade %.2f) final_ms %d' % (len(out) / SR, speed, fin))

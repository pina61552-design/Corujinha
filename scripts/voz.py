#!/usr/bin/env python3
"""Gera a voz (Kokoro pm_alex, pt-BR) e as marcas de um video quiz.
Uso: python3 scripts/voz.py data/quiz_016.json
Escreve: data/<video_id>.marcas.json  e  out/voz.wav
Shorts (categoria 'short'): ajusta a velocidade e o fecho para dar exatamente duracao_alvo_s (60,0 s).
Outros videos: duracao natural (fecho = fala + 2 s).
"""
import json, sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from pedalboard import Pedalboard, HighpassFilter, Compressor, Reverb, Limiter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voz_expressiva   # reserva: Kokoro com entoacao de ? e !
import voz_edge   # voz neural Edge (pt-BR-AntonioNeural), entoacao natural de ? e !
MOTOR = os.environ.get('MOTOR_VOZ', 'edge')   # 'edge' (padrao) ou 'kokoro'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(sys.argv[1]))
VID = V['video_id']; SR = 24000
k = Kokoro(os.path.join(RAIZ, 'rig', 'kokoro.onnx'), os.path.join(RAIZ, 'rig', 'voices.bin'))
LETRAS = 'ABCD'

# Verdadeiro/falso: sem letras A, B, C (o item traz 'afirmacao' e correta 'V' ou 'F', sem 'opcoes')
def e_vf(it): return 'opcoes' not in it and 'afirmacao' in it
def ops_item(it): return ['Verdadeiro', 'Falso'] if e_vf(it) else it['opcoes']
def fala_op(i, it): return ('%s.' % ops_item(it)[i]) if e_vf(it) else ('%s, %s.' % (LETRAS[i], it['opcoes'][i]))
def fala_resp(it):
    if e_vf(it): return 'É %s!' % ('verdadeiro' if it['correta'] == 'V' else 'falso')
    return 'É a %s, %s!' % (it['correta'], it['opcoes'][LETRAS.index(it['correta'])])

def clip(txt, speed):
    if MOTOR == 'edge':
        try: return voz_edge.sintetizar(k, txt, speed)
        except Exception as e: print('AVISO: Edge falhou (%r); a usar Kokoro' % (e,))
    return voz_expressiva.sintetizar(k, txt, speed)

HOOK = V['gancho_fala']; CONC = V['conclusao_fala']
LEAD, TAILQ, REV, GAPQ, GAPO = 0.12, 0.30, 1700, 0.12, 0.08
curto = V.get('categoria') == 'short' and not V.get('duracao_livre')   # duracao_livre: Pagina e YouTube Shorts (60 a 90 s, sem encurtar)
ALVO = int(round(V.get('duracao_alvo_s', 60) * 1000))

def montar(speed):
    h = clip(HOOK, speed); c = clip(CONC, speed); its = []
    for it in V['conteudo']:
        q = clip(it['pergunta_fala'], speed)
        ops = [clip(fala_op(i, it), speed) for i in range(len(ops_item(it)))]
        r = clip(fala_resp(it), speed)
        e = clip(it['explicacao'], speed) if (V.get('categoria') == 'longo' and it.get('explicacao')) else None
        rev = REV if e is None else max(REV, round((0.08 + len(r) / SR + 0.30 + len(e) / SR + 0.50) * 1000))   # longo: resposta + curiosidade lida
        pos = LEAD + len(q) / SR + GAPQ; offs = []
        for o in ops:
            offs.append(pos); pos += len(o) / SR + GAPO
        its.append(dict(q=q, ops=ops, r=r, e=e, rev=rev, offs=offs, leit=round((pos - GAPO + TAILQ) * 1000),
                        cont=int(it.get('tempo', 5)) * 1000))
    return h, c, its

velocidades = (1.0, 1.04, 1.08, 1.12, 1.16) if curto else (1.0,)
for speed in velocidades:
    h, c, its = montar(speed)
    ab = round((len(h) / SR + 0.30) * 1000); fin_min = round((len(c) / SR + 0.15 + 0.35) * 1000)
    corpo = ab + sum(i['leit'] + i['cont'] + i['rev'] for i in its)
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
falas = []; ev = {'whoosh': [0.0], 'tick': [], 'ding': [], 'fim': []}
def fala(txt, x, at): falas.append((txt, at, len(x) / SR))
put(h, 0.05); fala(HOOK, h, 0.05); pos = ab / 1000; marcas = {'itens': []}
for it in its:
    put(it['q'], pos + LEAD); fala(V['conteudo'][len(marcas['itens'])]['pergunta_fala'], it['q'], pos + LEAD); ev['whoosh'].append(pos)
    for j_, (o, off) in enumerate(zip(it['ops'], it['offs'])):
        put(o, pos + off); fala(fala_op(j_, V['conteudo'][len(marcas['itens'])]), o, pos + off)
    marcas['itens'].append({'leitura_ms': it['leit'], 'revelacao_ms': it['rev'],
                            'opcoes_ms': [max(0, round((off - 0.06) * 1000)) for off in it['offs']]})
    t0 = pos + it['leit'] / 1000
    ev['tick'] += [t0 + j for j in range(it['cont'] // 1000)]
    pos += it['leit'] / 1000 + it['cont'] / 1000; ev['ding'].append(pos); put(it['r'], pos + 0.08)
    ic_ = len(marcas['itens']) - 1; ct_ = V['conteudo'][ic_]
    fala(fala_resp(ct_), it['r'], pos + 0.08)
    if it['e'] is not None:
        put(it['e'], pos + 0.08 + len(it['r']) / SR + 0.30); fala(ct_['explicacao'], it['e'], pos + 0.08 + len(it['r']) / SR + 0.30)   # curiosidade lida depois da resposta (só vídeos longos)
    pos += it['rev'] / 1000
put(c, pos + 0.15); fala(CONC, c, pos + 0.15); ev['fim'].append(pos)
marcas['abertura_ms'] = ab; marcas['final_ms'] = fin
buf = buf[:int(total / 1000 * SR)]
os.makedirs(os.path.join(RAIZ, 'data'), exist_ok=True); os.makedirs(os.path.join(RAIZ, 'out'), exist_ok=True)
json.dump(marcas, open(os.path.join(RAIZ, 'data', VID + '.marcas.json'), 'w'), indent=1)
board = Pedalboard([HighpassFilter(95), Compressor(threshold_db=-22, ratio=2.5, attack_ms=8, release_ms=110),
                    Reverb(room_size=0.05, damping=0.7, wet_level=0.03, dry_level=0.97), Limiter(threshold_db=-1.0)])
out = board(buf.reshape(1, -1), SR)[0]
sf.write(os.path.join(RAIZ, 'out', 'voz_bruta.wav'), out, SR)
import subprocess   # melhoria final: limpeza, brilho, 48 kHz e -16 LUFS
r = subprocess.run([sys.executable, os.path.join(RAIZ, 'scripts', 'melhorar_audio.py'), os.path.join(RAIZ, 'out', 'voz_bruta.wav'), os.path.join(RAIZ, 'out', 'voz.wav')], capture_output=True, text=True)
print(r.stdout.strip() or r.stderr.strip()[-300:])
if r.returncode: sf.write(os.path.join(RAIZ, 'out', 'voz.wav'), out, SR)
print('voz gravada %.3f s (velocidade %.2f) final_ms %d' % (len(out) / SR, speed, fin))

# ---------- sons de efeito (sintetizados, sem direitos de autor) ----------
sfx = np.zeros(len(out), np.float32)
def env(n, a=0.004, d=8.0):
    t = np.arange(n) / SR; e = np.exp(-d * t); k = int(a * SR); e[:k] *= np.linspace(0, 1, k); return e
def tom(freq, dur, amp, d=8.0):
    n = int(dur * SR); t = np.arange(n) / SR; return amp * np.sin(2 * np.pi * freq * t) * env(n, d=d)
def poe(x, at):
    i = int(at * SR)
    if i < len(sfx): sfx[i:i + len(x)] += x[:len(sfx) - i]
rng = np.random.default_rng(7)
for at in ev['whoosh']:
    n = int(0.35 * SR); r = rng.standard_normal(n).astype(np.float32)
    k = np.cumsum(r); k = np.convolve(k - np.convolve(k, np.ones(400) / 400, 'same'), np.ones(6) / 6, 'same')
    k = k / (np.max(np.abs(k)) + 1e-9); w = np.sin(np.linspace(0, np.pi, n)) ** 2
    poe((0.16 * k * w).astype(np.float32), max(0, at - 0.05))
for j, at in enumerate(ev['tick']):
    ultimo = (j % 5 == 4)   # contagem de 5 s: o ultimo tique e mais agudo
    poe(tom(1900 if ultimo else 1250, 0.09, 0.22 if ultimo else 0.14, d=40), at)
for at in ev['ding']:
    poe(tom(880, 0.9, 0.18, d=5) + tom(1320, 0.9, 0.12, d=6) + tom(1760, 0.9, 0.06, d=8), at)
for at in ev['fim']:
    for j, f in enumerate((523.25, 659.25, 783.99, 1046.5)): poe(tom(f, 0.7, 0.14, d=4), at + 0.09 * j)
sf.write(os.path.join(RAIZ, 'out', 'sfx.wav'), np.clip(sfx, -1, 1), SR)

# ---------- legendas animadas palavra a palavra (ASS) ----------
def t_ass(t):
    h_, r_ = divmod(t, 3600); m_, s_ = divmod(r_, 60); return '%d:%02d:%05.2f' % (h_, m_, s_)
import re
def limpa(t): return re.sub(r'<[^>]+>', '', t)
H16 = os.environ.get('FORMATO', '9x16') == '16x9'
LW, LH, FS, MV = (1920, 1080, 54, 70) if H16 else (1080, 1920, 58, 500)
L = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: %d' % LW, 'PlayResY: %d' % LH, 'WrapStyle: 0', '',
     '[V4+ Styles]',
     'Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding',
     'Style: Leg,Inter,%d,&H0000E5FF,&H00FFFFFF,&H00201010,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,90,90,%d,1' % (FS, MV),
     '', '[Events]', 'Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
for txt, at, dur in falas:   # legendas em TODA a fala (abertura, pergunta, opcoes, resposta, curiosidade e final)
    pal = limpa(txt).replace('!', '! ').replace('?', '? ').split()
    pesos = [max(2, len(re.sub(r'\W', '', w))) for w in pal]; tot = float(sum(pesos)); acc = 0.0; partes = []
    for w, pe in zip(pal, pesos):
        cs = max(1, int(round(dur * 100 * pe / tot))); partes.append('{\\kf%d}%s' % (cs, w)); acc += pe
    # cada palavra "salta" (zoom 118% -> 100%) quando entra a cor de destaque
    L.append('Dialogue: 0,%s,%s,Leg,,0,0,0,,{\\fad(120,160)}%s' % (t_ass(at), t_ass(at + dur + 0.06), ' '.join(partes)))
open(os.path.join(RAIZ, 'out', 'legendas.ass'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('sfx e legendas gravados (%d falas, %d tiques, %d dings)' % (len(falas), len(ev['tick']), len(ev['ding'])))

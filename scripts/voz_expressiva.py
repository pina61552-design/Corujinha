#!/usr/bin/env python3
"""Voz Kokoro mais natural: entoacao de pergunta (?) e exclamacao (!), pausas por virgula, mistura de vozes para suavizar.
sintetizar(kokoro, texto, velocidade) -> numpy float32 (24 kHz)"""
import re, numpy as np
from pedalboard import Pedalboard, PitchShift, Gain
from pronuncia import preparar
SR = 24000
VOZ_A, VOZ_B, PESO_B = 'pm_alex', 'pm_santa', 0.25   # 75% alex + 25% santa: menos metalico e mais suave
_estilo = {}
def estilo(k):
    if 'mix' not in _estilo:
        _estilo['mix'] = (1 - PESO_B) * k.get_voice_style(VOZ_A) + PESO_B * k.get_voice_style(VOZ_B)
    return _estilo['mix']
def _tail_shift(x, st, frac, fade=0.05):
    """sobe (ou desce) o tom so no fim da frase: e isto que faz a pergunta soar a pergunta."""
    n = len(x); i = int(n * (1 - frac)); cab = x[:i]; fim = x[i:]
    if len(fim) < 800: return x
    for_ = Pedalboard([PitchShift(semitones=st)])(fim.reshape(1, -1), SR)[0][:len(fim)]
    r = np.linspace(0, 1, min(int(fade * SR), len(fim))); w = np.ones(len(fim), np.float32); w[:len(r)] = r
    mix = for_ * w + fim * (1 - w); return np.concatenate([cab, mix]).astype(np.float32)
def _frase(k, f, speed):
    f = f.strip()
    if not re.search(r'\w', f): return None
    final = f[-1]
    sp = speed * (1.05 if final == '!' else 0.97 if final == '?' else 1.0)
    s, _ = k.create(preparar(f), voice=estilo(k), speed=sp, lang='pt-br'); s = np.asarray(s, np.float32)
    idx = np.where(np.abs(s) > 0.012)[0]
    if len(idx): s = s[max(0, idx[0] - int(.03 * SR)):min(len(s), idx[-1] + int(.06 * SR))]
    if final == '?': s = _tail_shift(s, +2.2, 0.28)
    elif final == '!':
        s = Pedalboard([PitchShift(semitones=+0.6), Gain(1.5)])(s.reshape(1, -1), SR)[0].astype(np.float32)
        s = _tail_shift(s, -0.8, 0.18)   # exclamacao: energia no meio e queda firme no fim
    return s
def sintetizar(k, txt, speed=1.0):
    partes = [p for p in re.findall(r'[^.?!]+[.?!]?', txt) if p.strip()]
    saida = []
    for j, p in enumerate(partes):
        s = _frase(k, p, speed)
        if s is None: continue
        if saida: saida.append(np.zeros(int((0.16 if p.strip()[-1:] in '?!' else 0.12) * SR), np.float32))
        saida.append(s)
    x = np.concatenate(saida) if saida else np.zeros(SR // 10, np.float32)
    n = int(.01 * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x

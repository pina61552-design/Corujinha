#!/usr/bin/env python3
"""Voz neural gratuita (Microsoft Edge TTS, pt-BR) com entoacao natural de ? e !.
sintetizar(k, texto, velocidade) -> numpy float32 (24 kHz), mesma interface do voz_expressiva (k e ignorado).
Variaveis de ambiente: VOZ_EDGE (padrao pt-BR-ThalitaMultilingualNeural)."""
import os, re, asyncio, subprocess, tempfile, numpy as np, soundfile as sf
import edge_tts
SR = 24000
VOZ = os.environ.get('VOZ_EDGE', 'pt-BR-ThalitaMultilingualNeural')
def _pct(x): return '%+d%%' % round(x)
def _hz(x): return '%+dHz' % round(x)
async def _tts(txt, voz, rate, pitch, vol, arq):
    await edge_tts.Communicate(txt, voz, rate=rate, pitch=pitch, volume=vol).save(arq)
def _frase(f, speed, voz):
    f = f.strip()
    if not re.search(r'\w', f): return None
    fim = f[-1]
    rate = (speed - 1) * 100 + (6 if fim == '!' else -3 if fim == '?' else 0)
    pitch = 4 if fim == '!' else 2 if fim == '?' else 0
    vol = '+10%' if fim == '!' else '+0%'
    with tempfile.TemporaryDirectory() as d:
        mp3 = os.path.join(d, 'a.mp3'); wav = os.path.join(d, 'a.wav')
        for t in range(4):
            try: asyncio.run(_tts(f, voz, _pct(rate), _hz(pitch), vol, mp3)); break
            except Exception:
                if t == 3: raise
        s, sr0 = sf.read(mp3, dtype='float32')   # libsndfile le mp3 (a Edge devolve 24 kHz mono)
        if s.ndim > 1: s = s.mean(axis=1)
        if sr0 != SR:
            from scipy.signal import resample_poly
            from math import gcd
            g = gcd(SR, sr0); s = resample_poly(s, SR // g, sr0 // g).astype(np.float32)
    idx = np.where(np.abs(s) > 0.012)[0]
    if len(idx): s = s[max(0, idx[0] - int(.03 * SR)):min(len(s), idx[-1] + int(.06 * SR))]
    return s.astype(np.float32)
def sintetizar(k, txt, speed=1.0, voz=None):
    voz = voz or VOZ
    partes = [p for p in re.findall(r'[^.?!]+[.?!]?', txt) if p.strip()]
    saida = []
    for p in partes:
        s = _frase(p, speed, voz)
        if s is None: continue
        if saida: saida.append(np.zeros(int((0.18 if p.strip()[-1:] in '?!' else 0.12) * SR), np.float32))
        saida.append(s)
    x = np.concatenate(saida) if saida else np.zeros(SR // 10, np.float32)
    n = int(.01 * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x

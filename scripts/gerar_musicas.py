#!/usr/bin/env python3
"""Gera a biblioteca de 5 músicas originais do Quiz Factory (sem direitos de autor).
Uso: python3 scripts/gerar_musicas.py        -> assets/musica/<nome>.mp3 (+ .wav)
Todas as músicas são sintetizadas aqui (sem samples de terceiros) e fazem loop sem corte.
O motor mistura-as a -18 dB (campo "musica_db"), por isso saem com volume normal."""
import numpy as np, pathlib, subprocess
from scipy.signal import fftconvolve

SR = 44100
raiz = pathlib.Path(__file__).resolve().parent.parent
saida = raiz / "assets" / "musica"
saida.mkdir(parents=True, exist_ok=True)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

# ---------- instrumentos (devolvem mono) ----------
def tt(d): return np.arange(int(d * SR)) / SR

def env_ad(n, a, rel):
    e = np.ones(n)
    na = max(1, int(a * SR)); nr = max(1, min(n, int(rel * SR)))
    e[:na] *= np.linspace(0, 1, na)[:min(na, n)] if na <= n else 1
    e[-nr:] *= np.linspace(1, 0, nr)
    return e

def marimba(m, d=0.5):
    t = tt(d); f = hz(m)
    s = np.sin(2*np.pi*f*t)*np.exp(-t/0.18) + 0.45*np.sin(2*np.pi*f*4*t)*np.exp(-t/0.04) + 0.15*np.sin(2*np.pi*f*10*t)*np.exp(-t/0.02)
    return s * 0.9

def pluck(m, d=0.45, bright=1.0):
    t = tt(d); f = hz(m)
    s = sum((1/(k**1.3)) * np.sin(2*np.pi*f*k*t) * np.exp(-t/(0.22/ (1+0.4*(k-1))*bright + 0.01)) for k in range(1, 7))
    return s * 0.6

def bell(m, d=1.8):
    t = tt(d); f = hz(m)
    parts = [(1, 1.0, 1.4), (2.76, 0.5, 0.9), (5.4, 0.25, 0.5), (8.93, 0.12, 0.3)]
    return sum(a * np.sin(2*np.pi*f*r*t) * np.exp(-t/dc) for r, a, dc in parts) * 0.6

def pad(m, d, att=0.5, rel=0.8, bright=0.6):
    t = tt(d); f = hz(m); s = np.zeros_like(t)
    for det in (-0.12, 0.0, 0.12):
        ff = f * 2 ** (det/12)
        for k, a in ((1, 1.0), (2, 0.5*bright), (3, 0.3*bright), (4, 0.15*bright)):
            s += a * np.sin(2*np.pi*ff*k*t + det*k)
    n = len(t); e = np.ones(n)
    na = int(att*SR); nr = int(rel*SR)
    e[:na] = np.linspace(0, 1, na); e[-nr:] = np.minimum(e[-nr:], np.linspace(1, 0, nr))
    return s * e * 0.12

def bass(m, d=0.45, dec=0.35):
    t = tt(d); f = hz(m)
    s = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*f*2*t) + 0.1*np.sin(2*np.pi*f*3*t)
    e = np.exp(-t/dec); e[:200] *= np.linspace(0, 1, 200)
    return np.tanh(s * e * 1.6) * 0.7

def kick(d=0.3):
    t = tt(d); fr = 45 + 90*np.exp(-t/0.04)
    ph = 2*np.pi*np.cumsum(fr)/SR
    return np.sin(ph) * np.exp(-t/0.11) * 1.0

def noise_burst(d, dec, hp=True, seed=0):
    r = np.random.default_rng(seed); n = r.standard_normal(int(d*SR)); t = tt(d)
    if hp: n = np.diff(n, prepend=0)
    return n * np.exp(-t/dec)

def hat(open_=False, seed=1): return noise_burst(0.25 if open_ else 0.08, 0.09 if open_ else 0.02, True, seed) * 0.25
def shaker(seed=2): return noise_burst(0.12, 0.04, True, seed) * 0.28
def clap(seed=3):
    s = np.zeros(int(0.3*SR))
    for i, off in enumerate((0, 0.012, 0.026)):
        b = noise_burst(0.2, 0.05 if i < 2 else 0.09, True, seed+i); o = int(off*SR); s[o:o+len(b)] += b[:len(s)-o]
    return s * 0.28
def tick(seed=4): return noise_burst(0.03, 0.006, True, seed) * 0.55

def whistle(m, d, vib=5.0, vd=0.25):
    t = tt(d); f = hz(m) * (1 + 0.006*np.sin(2*np.pi*vib*t) * np.minimum(1, t/0.25))
    ph = 2*np.pi*np.cumsum(f)/SR
    s = np.sin(ph) + 0.08*np.sin(2*ph)
    n = len(t); e = np.ones(n); na = int(0.03*SR); nr = min(n, int(0.12*SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr)
    return s * e * 0.5

def riser(d):
    t = tt(d); r = np.random.default_rng(9).standard_normal(len(t))
    r = np.diff(r, prepend=0)
    return r * (t/d)**2 * 0.22

# ---------- mistura ----------
class Mix:
    def __init__(self, dur, tail=4.0):
        self.loop = int(dur*SR); self.n = self.loop + int(tail*SR)
        self.dry = np.zeros((2, self.n)); self.wet = np.zeros((2, self.n))
    def add(self, sig, t0, g=1.0, pan=0.0, send=0.0):
        i = int(t0*SR)
        if i >= self.n: return
        sig = sig[:self.n - i]; j = i + len(sig)
        l = g*np.cos((pan+1)*np.pi/4); r = g*np.sin((pan+1)*np.pi/4)
        self.dry[0, i:j] += sig*l; self.dry[1, i:j] += sig*r
        if send:
            self.wet[0, i:j] += sig*l*send; self.wet[1, i:j] += sig*r*send
    def render(self, rev=1.6, wet=0.6, seed=7):
        r = np.random.default_rng(seed); L = int(rev*SR); t = np.arange(L)/SR
        ir = [r.standard_normal(L)*np.exp(-t*4.2/rev) for _ in range(2)]
        for k in range(2): ir[k][:int(0.012*SR)] *= np.linspace(0, 1, int(0.012*SR))
        out = self.dry.copy()
        for k in range(2):
            w = fftconvolve(self.wet[k], ir[k])[:self.n] / np.sqrt(L) * 0.06
            out[k] += w * wet * 8
        # loop sem corte: a cauda volta ao início
        tail = self.n - self.loop
        out[:, :tail] += out[:, self.loop:self.loop+tail]
        out = out[:, :self.loop]
        out = np.tanh(out * 0.9)
        out *= 0.7 / np.max(np.abs(out))
        return out

def guardar(nome, y):
    w = saida / f"{nome}.wav"
    pcm = (np.clip(y.T, -1, 1) * 32767).astype("<i2")
    import wave
    with wave.open(str(w), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(w), "-b:a", "192k", str(saida / f"{nome}.mp3")], check=True)

# ---------- teoria ----------
MAIOR = [0, 2, 4, 5, 7, 9, 11]; MENOR = [0, 2, 3, 5, 7, 8, 10]; DORIO = [0, 2, 3, 5, 7, 9, 10]
def triade(root, q):
    iv = {"M": (0, 4, 7), "m": (0, 3, 7), "sus": (0, 5, 7), "dim": (0, 3, 6)}[q]
    return [root + i for i in iv]

def compor(nome, bpm, tonica, escala, prog, camadas, seed, alvo=90.0, mel_oitava=12, swing=0.0):
    """prog: lista de (grau_em_semitons, qualidade) — um acorde por compasso.
    camadas: função(ciclo) -> conjunto de camadas ativas."""
    beat = 60/bpm; bar = 4*beat
    ncomp = int(round(alvo/bar/len(prog))) * len(prog)
    dur = ncomp * bar
    mix = Mix(dur); rng = np.random.default_rng(seed)
    esc = [tonica + 12*o + s for o in range(-1, 3) for s in escala]
    # duas frases de melodia (A e B) reutilizadas -> soa a música e não a ruído
    def frase(sem):
        r = np.random.default_rng(sem); out = []
        pos = 7
        for b in range(len(prog)):
            ac = [n % 12 for n in triade(tonica + prog[b][0], prog[b][1])]
            ritmo = r.choice([0, 1, 2], p=[0.4, 0.4, 0.2])
            tempos = [[0, 1.5, 2, 3], [0, 1, 2, 2.5, 3.5], [0, 2, 3]][ritmo]
            notas = []
            for tp in tempos:
                cand = [i for i, n in enumerate(esc) if abs(i - pos) <= 2 and (n % 12 in ac if tp % 1 == 0 and tp in (0, 2) else True) and 8 <= i <= 17]
                if not cand: cand = [pos]
                pos = int(r.choice(cand)); notas.append((tp, esc[pos]))
            out.append(notas)
        return out
    A, B = frase(seed+1), frase(seed+2)
    for c in range(ncomp):
        ciclo = c // len(prog); i = c % len(prog); t0 = c*bar
        ly = camadas(ciclo, c)
        raiz, q = prog[i]; ac = triade(tonica + raiz, q)
        if "pad" in ly:
            for n in ac: mix.add(pad(n - 12 + 12, bar + 0.4, 0.5, 0.8), t0 - 0.05 if t0 > 0 else t0, 0.9, rng.uniform(-.5, .5), 0.9)
        if "baixo" in ly:
            r0 = tonica + raiz - 24
            for b_, nn in enumerate([r0, r0, r0 + 7 if q != "sus" else r0, r0]):
                mix.add(bass(nn, beat*0.9), t0 + b_*beat, 0.9, 0.0)
        if "baixo_longo" in ly:
            mix.add(bass(tonica + raiz - 24, bar*0.95, 1.2), t0, 0.85)
        if "baixo_pulso" in ly:
            r0 = tonica + raiz - 24
            for k in range(8):
                mix.add(bass(r0 if k % 4 != 3 else r0 + 12, beat*0.45, 0.2), t0 + k*beat/2, 0.7)
        if "arp" in ly or "arp_rapido" in ly:
            padrao = [0, 1, 2, 3, 2, 1, 2, 1] if "arp" in ly else [0, 2, 1, 3, 0, 2, 1, 3, 0, 2, 1, 3, 0, 2, 1, 3]
            sub = beat/2 if "arp" in ly else beat/4
            tons = [ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[0] + 24]
            for k, p in enumerate(padrao):
                sw = swing*sub if k % 2 else 0
                inst = marimba(tons[p], 0.5) if nome != "tensao" else pluck(tons[p], 0.3, 0.7)
                mix.add(inst, t0 + k*sub + sw, 0.55 if k % 2 else 0.75, -0.4 + 0.8*(k % 4)/3, 0.5)
        if "mel_sino" in ly or "mel_apito" in ly:
            fr = (A if (ciclo % 2 == 0) else B)[i]
            for tp, nn in fr:
                nn += mel_oitava - 12 + 12
                if "mel_sino" in ly: mix.add(bell(nn, 1.8), t0 + tp*beat, 0.65, 0.25, 1.0)
                else: mix.add(whistle(nn, beat*0.9), t0 + tp*beat, 0.5, 0.15, 0.4)
        if "kick4" in ly:
            for b_ in range(4): mix.add(kick(), t0 + b_*beat, 0.85)
        if "kick2" in ly:
            for b_ in (0, 2): mix.add(kick(), t0 + b_*beat, 0.75)
        if "clap" in ly:
            for b_ in (1, 3): mix.add(clap(), t0 + b_*beat, 0.8, 0.1)
        if "hat8" in ly:
            for k in range(8): mix.add(hat(False, 10+k), t0 + k*beat/2, 0.8 if k % 2 else 0.55, 0.3)
        if "hat_contra" in ly:
            for k in range(4): mix.add(hat(True, 20), t0 + k*beat + beat/2, 0.7, 0.3)
        if "shaker" in ly:
            for k in range(8): mix.add(shaker(30+k), t0 + k*beat/2 + (swing*beat/2 if k % 2 else 0), 0.9 if k % 2 else 0.6, -0.3)
        if "tiquetaque" in ly:
            for k in range(4): mix.add(tick(40+k), t0 + k*beat, 0.8 if k == 0 else 0.5, 0.0)
        if "riser" in ly:
            mix.add(riser(bar), t0, 0.8)
    return mix.render(), dur

# ---------- as 5 músicas ----------
def grupos(*conj):
    """devolve camadas por ciclo (repete a última)."""
    return lambda ciclo, c: set(conj[min(ciclo, len(conj)-1)])

MUSICAS = {}

# 1) curiosidade-leve — C maior, 100 bpm, marimba suave e sinos (Modelos 1, 4, ...)
MUSICAS["curiosidade-leve"] = dict(
    bpm=100, tonica=60-12, escala=MAIOR, seed=11,
    prog=[(0, "M"), (9, "m"), (5, "M"), (7, "M")],
    camadas=lambda ci, c: [{"pad", "arp"}, {"pad", "arp", "baixo_longo", "shaker"}, {"pad", "arp", "baixo", "shaker", "mel_sino"},
                           {"pad", "arp", "baixo", "shaker", "mel_sino", "kick2"}][min(ci, 3)] if ci % 8 != 7 else {"pad", "arp", "baixo_longo"})

# 2) tensao — Lá menor, 110 bpm, pulso grave e tiquetaque (relógio a contar)
MUSICAS["tensao"] = dict(
    bpm=110, tonica=57-12, escala=MENOR, seed=22,
    prog=[(0, "m"), (0, "m"), (8, "M"), (7, "M")],
    camadas=lambda ci, c: {"pad", "baixo_pulso", "tiquetaque"} | ({"arp"} if ci >= 1 else set()) | ({"kick2", "hat8"} if ci >= 2 else set()) | ({"riser"} if (c % 8 == 7) else set()))

# 3) rapida-120bpm — Sol maior, 120 bpm, energia leve (Relâmpago)
MUSICAS["rapida-120bpm"] = dict(
    bpm=120, tonica=55-12, escala=MAIOR, seed=33,
    prog=[(0, "M"), (7, "M"), (9, "m"), (5, "M")],
    camadas=lambda ci, c: {"pad", "arp_rapido", "kick4", "hat_contra"} | ({"clap", "baixo"} if ci >= 1 else set()) | ({"mel_apito", "hat8"} if ci >= 2 else set()),
    mel_oitava=12)

# 4) misterio — Ré dórico, 80 bpm, sinos esparsos e pad largo (Zoom, Sombra, Logotipo)
MUSICAS["misterio"] = dict(
    bpm=80, tonica=62-12, escala=DORIO, seed=44,
    prog=[(0, "m"), (5, "M"), (10, "M"), (0, "m")],
    camadas=lambda ci, c: {"pad"} | ({"mel_sino"} if ci >= 1 else set()) | ({"baixo_longo"} if ci >= 2 else set()) | ({"shaker"} if ci >= 4 else set()),
    mel_oitava=12)

# 5) leve-divertida — Fá maior, 112 bpm, apito e swing (Emojis, Personalidade, Complete a palavra)
MUSICAS["leve-divertida"] = dict(
    bpm=112, tonica=53, escala=MAIOR, seed=55, swing=0.18,
    prog=[(0, "M"), (0, "M"), (5, "M"), (7, "M")],
    camadas=lambda ci, c: {"arp", "baixo", "shaker"} | ({"clap"} if ci >= 1 else set()) | ({"mel_apito", "pad"} if ci >= 2 else set()) | ({"kick2"} if ci >= 3 else set()))

if __name__ == "__main__":
    import sys
    alvo = sys.argv[1:] or list(MUSICAS)
    for nome in alvo:
        cfg = dict(MUSICAS[nome])
        y, dur = compor(nome, cfg.pop("bpm"), cfg.pop("tonica"), cfg.pop("escala"), cfg.pop("prog"), cfg.pop("camadas"), cfg.pop("seed"), **cfg)
        guardar(nome, y)
        print(f"✔ {nome}: {dur:.1f} s")

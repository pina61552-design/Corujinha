#!/usr/bin/env python3
"""Gera data/<video_id>.fala.json: volume da voz a cada 40 ms (0 a 1) para o Corujinha mexer ao falar.
Uso: python3 scripts/gerar_fala.py voz_alinhada.wav quiz_001   (o áudio tem de estar alinhado com o vídeo, só voz)"""
import json, subprocess, sys, pathlib
import numpy as np
audio, vid = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg","-v","error","-i",audio,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32)/32768
passo = 40; n = 16000*passo//1000
rms = np.array([np.sqrt(np.mean(x[i:i+n]**2)+1e-12) for i in range(0, len(x)-n, n)])
ref = np.percentile(rms[rms > 0.004], 90) if (rms > 0.004).any() else 1
v = np.clip(rms/ref, 0, 1); v[rms < 0.004] = 0
v = np.convolve(v, [0.25,0.5,0.25], mode="same")      # suaviza
out = pathlib.Path(__file__).resolve().parent.parent/"data"/f"{vid}.fala.json"
out.write_text(json.dumps({"passo_ms": passo, "v": [round(float(a),3) for a in v]}))
print(out, len(v), "pontos")

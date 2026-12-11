#!/usr/bin/env python3
"""Melhora a voz (so ffmpeg, gratis): corta rumbles, tira ruido leve, suaviza os 'ss', tira o 'ronco' dos graves (corta 220 Hz),
da clareza, comprime, normaliza a -16 LUFS (2 passagens) e exporta a 48 kHz.
Uso: python3 scripts/melhorar_audio.py out/voz.wav [out/voz_hq.wav]"""
import json, re, subprocess, sys
ent = sys.argv[1]; sai = sys.argv[2] if len(sys.argv) > 2 else ent.replace('.wav', '_hq.wav')
CADEIA = ('highpass=f=95,afftdn=nr=6:nf=-45:tn=0,deesser=i=0.4:m=0.5:f=0.5,'
          'equalizer=f=220:t=q:w=1.0:g=-1.8,equalizer=f=3000:t=q:w=1.0:g=1.4,equalizer=f=9000:t=h:w=0.7:g=0.8,'
          'acompressor=threshold=-21dB:ratio=2.4:attack=8:release=110:makeup=2,')
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *a], capture_output=True, text=True)
p1 = ff('-i', ent, '-af', CADEIA + 'loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json', '-f', 'null', '-')
m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.S).group(0))
ln = ('loudnorm=I=-16:TP=-1.5:LRA=7:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true'
      % (m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset']))
p2 = ff('-i', ent, '-af', CADEIA + ln + ',aresample=48000', '-c:a', 'pcm_s16le', sai)
if p2.returncode: sys.exit(p2.stderr[-600:])
print('voz melhorada ->', sai, '| entrada %s LUFS -> -16 LUFS' % m['input_i'])

#!/usr/bin/env python3
"""Compara vozes: Kokoro atual vs Edge neural (varias vozes). Escreve out_teste/*.wav"""
import os, sys, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRASES = ['Prepare-se para o quiz! Será que você sabe qual é a capital do Brasil?',
          'A, Rio de Janeiro. B, Brasília. C, Salvador.',
          'É a B, Brasília! Muito bem!',
          'Você acertou! Que incrível! Vamos para a próxima pergunta?']
TXT = ' '.join(FRASES); SP = np.zeros(int(0.5 * 24000), np.float32)
os.makedirs('out_teste', exist_ok=True)
import voz_edge
for v in ['pt-BR-ThalitaMultilingualNeural', 'pt-BR-FranciscaNeural', 'pt-BR-AntonioNeural']:
    try:
        x = np.concatenate([np.concatenate([voz_edge.sintetizar(None, f, 1.0, v), SP]) for f in FRASES])
        sf.write('out_teste/edge_%s.wav' % v.split('-')[2].replace('Neural', ''), x, 24000); print('ok', v, len(x) / 24000)
    except Exception as e: print('FALHOU', v, repr(e)[:200])
try:
    from kokoro_onnx import Kokoro
    import voz_expressiva
    k = Kokoro(os.path.join(RAIZ, 'rig', 'kokoro.onnx'), os.path.join(RAIZ, 'rig', 'voices.bin'))
    x = np.concatenate([np.concatenate([voz_expressiva.sintetizar(k, f, 1.0), SP]) for f in FRASES])
    sf.write('out_teste/kokoro_atual.wav', x, 24000); print('ok kokoro', len(x) / 24000)
except Exception as e: print('FALHOU kokoro', repr(e)[:200])

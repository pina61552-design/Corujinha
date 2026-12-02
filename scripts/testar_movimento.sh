#!/bin/sh
# Avisa se alguma parte do vídeo ficar parada mais de 1 segundo (o Facebook não gosta de vídeos estáticos).
# Uso: sh scripts/testar_movimento.sh output/<video>.mp4
ffmpeg -hide_banner -i "$1" -vf "freezedetect=n=-50dB:d=1" -an -f null - 2>&1 | grep -E "freeze_(start|duration)" || echo "✅ Sem partes paradas (mais de 1 s)."

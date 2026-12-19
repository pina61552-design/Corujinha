#!/bin/bash
# Poe a miniatura (versao "perfil") no INICIO do video, para publicar no perfil pessoal do Facebook
# (o perfil nao tem acao de capa). Uso: scripts/perfil_com_miniatura.sh video.mp4 miniatura.jpg saida.mp4 [segundos]
set -e
V="$1"; M="$2"; S="$3"; D="${4:-1.2}"
W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of default=nw=1:nk=1 "$V" | head -1)
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of default=nw=1:nk=1 "$V" | head -1)
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of default=nw=1:nk=1 "$V" | head -1)
AR=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of default=nw=1:nk=1 "$V" | head -1); AR=${AR:-44100}
ffmpeg -y -loglevel error -loop 1 -t "$D" -i "$M" -f lavfi -t "$D" -i "anullsrc=r=$AR:cl=stereo" \
  -vf "scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,fps=$FPS,format=yuv420p" \
  -c:v libx264 -preset veryfast -crf 18 -c:a aac -ar "$AR" -ac 2 -shortest _intro.mp4
ffmpeg -y -loglevel error -i "$V" -vf "fps=$FPS,format=yuv420p" -c:v libx264 -preset veryfast -crf 18 -c:a aac -ar "$AR" -ac 2 _corpo.mp4
printf "file '_intro.mp4'\nfile '_corpo.mp4'\n" > _lista.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i _lista.txt -c copy -movflags +faststart "$S"
rm -f _intro.mp4 _corpo.mp4 _lista.txt
echo "ok $S"

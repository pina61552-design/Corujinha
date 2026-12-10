#!/bin/bash
# Uso: scripts/subir_miniatura.sh ficheiro.jpg video_id   (GH_TOKEN no ambiente)
# Poe a miniatura no repositorio publico (link raw.githubusercontent.com, que o Zapier consegue ler).
set -e
F="$1"; ID="$2"; REPO=pina61552-design/corujinha-videos; P="miniaturas/$ID.jpg"
SHA=$(gh api "repos/$REPO/contents/$P" --jq .sha 2>/dev/null || true)
[ ${#SHA} -eq 40 ] || SHA=""
B=$(base64 -w0 "$F")
if [ -n "$SHA" ]; then BODY="{\"message\":\"miniatura $ID\",\"content\":\"$B\",\"sha\":\"$SHA\"}"; else BODY="{\"message\":\"miniatura $ID\",\"content\":\"$B\"}"; fi
echo "$BODY" | gh api -X PUT "repos/$REPO/contents/$P" --input - --jq .content.path

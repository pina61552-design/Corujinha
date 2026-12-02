#!/usr/bin/env python3
"""Cria o vídeo (ou vídeos) de um JSON, um por formato listado em "formato".
Uso:
    python3 scripts/criar_video.py data/multipla_exemplo.json
    python3 scripts/criar_video.py data/multipla_exemplo.json --formato 9x16 --ate 20
    python3 scripts/criar_video.py data/multipla_exemplo.json --audio audio_quiz_001.mp3
O JSON é validado primeiro; se tiver erros, nada é renderizado."""
import json, pathlib, subprocess, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) < 2:
    sys.exit(__doc__)
ficheiro = sys.argv[1]
extra = sys.argv[2:]
video = json.loads(pathlib.Path(ficheiro).read_text(encoding="utf-8"))

if "--formato" in extra:                       # um só formato pedido
    formatos = [extra[extra.index("--formato") + 1]]
    extra = [x for i, x in enumerate(extra) if x != "--formato" and (i == 0 or extra[i - 1] != "--formato")]
else:
    formatos = [f.replace(":", "x") for f in video["formato"]]

for f in formatos:
    print(f"\n=== {video['video_id']} · {f} ===")
    r = subprocess.run(["node", str(raiz / "src/engine/renderer.js"), ficheiro, "--formato", f, *extra], cwd=raiz)
    if r.returncode != 0:
        sys.exit(r.returncode)

#!/usr/bin/env python3
"""Valida todos os JSONs da pasta data/ com o validator.js.
Uso:  python3 scripts/validar_tudo.py
Sai com código 1 se algum vídeo tiver erro (assim o lote não arranca)."""
import subprocess, sys, pathlib

raiz = pathlib.Path(__file__).resolve().parent.parent
r = subprocess.run(["node", str(raiz / "src/engine/validator.js"), "--todos"], cwd=raiz)
sys.exit(r.returncode)

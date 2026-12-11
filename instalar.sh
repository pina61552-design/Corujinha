#!/bin/sh
# Repoe o ambiente do Quiz Factory + Corujinha animado (correr no inicio de cada sessao)
pip install --break-system-packages -q kokoro-onnx num2words soundfile opencv-python-headless numpy scipy pedalboard
mkdir -p rig && cd rig
curl -sL -o rhubarb.zip https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip && unzip -qo rhubarb.zip
curl -sL -o kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -sL -o voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
echo "Pronto. Falta: motor v3.2 (zip) + as 6 imagens do Corujinha em /mnt/user-data/uploads. Ver LEIAME.txt"

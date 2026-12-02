import soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("kokoro.onnx", "voices.bin")
txt = ("Olá! Eu sou o Corujinha. Hoje vou testar o seu conhecimento! "
       "Será que você sabe qual é o maior oceano do mundo? "
       "Pense bem, e vamos lá!")
s, sr = k.create(txt, voice="pm_alex", speed=1.0, lang="pt-br")
sf.write("fala.wav", s, sr)
print(len(s)/sr, sr)

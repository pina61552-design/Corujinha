import wave, json, numpy as np, sys
SR = 24000
w = wave.open('/mnt/user-data/uploads/speech__12_.wav'); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32); w.close()
R = {  # corridas de fala (s) vistas nas pausas do áudio
 'h': [(0,2.887),(3.454,4.037)],
 'q1': [(4.670,5.274),(5.902,7.418),(7.914,8.380),(8.771,9.517),(9.802,10.576)], 'r1': [(11.223,11.698)],
 'q2': [(12.245,13.122),(13.751,15.419),(16.060,16.709),(17.017,17.756),(18.044,18.813)], 'r2': [(19.461,19.968)],
 'q3': [(20.625,21.571),(22.208,23.349),(23.760,25.256),(25.917,26.614),(26.892,28.005),(28.338,29.146)], 'r3': [(29.766,30.244)],
 'q4': [(30.887,31.830),(32.522,34.391),(34.832,35.726),(36.084,36.670),(37.155,38.228)], 'r4': [(38.947,39.489)],
 'c': [(40.126,40.947),(41.583,42.653),(43.286,44.288)],
}
PAD, GAP = float(sys.argv[1]), float(sys.argv[2]); REV = float(sys.argv[3]); LEAD, TAIL = 0.08, float(sys.argv[4]); FINAL_TAIL = float(sys.argv[5])
def clip(runs):
    out = []; 
    for k,(a,b) in enumerate(runs):
        a = max(0, a-PAD); b = min(len(x)/SR, b+PAD)
        out.append(x[int(a*SR):int(b*SR)])
        if k < len(runs)-1: out.append(np.zeros(int(GAP*SR), dtype=np.float32))
    return np.concatenate(out)
def fade(c, ms=8):
    n = int(SR*ms/1000); c = c.copy(); c[:n] *= np.linspace(0,1,n); c[-n:] *= np.linspace(1,0,n); return c
tr = []; pos = 0.0; marcas = {'itens': []}
def put(c, at):
    global tr; tr.append((at, fade(c)))
h = clip(R['h']); put(h, LEAD*0); abert = len(h)/SR + 0.30; pos = abert
for i in (1,2,3,4):
    q = clip(R['q%d'%i]); r = clip(R['r%d'%i])
    leit = len(q)/SR + LEAD + TAIL
    put(q, pos + LEAD); pos += leit
    pos += 5.0
    put(r, pos + 0.10); pos += REV
    marcas['itens'].append({'leitura_ms': round(leit*1000), 'revelacao_ms': round(REV*1000)})
c = clip(R['c']); fin = LEAD + len(c)/SR + FINAL_TAIL; put(c, pos + LEAD); pos += fin
marcas['abertura_ms'] = round(abert*1000); marcas['final_ms'] = round(fin*1000)
total = pos
print('TOTAL %.2f s | abertura %.2f | leituras %s | final %.2f' % (total, abert, [m['leitura_ms']/1000 for m in marcas['itens']], fin))
if len(sys.argv) > 6:
    buf = np.zeros(int(total*SR)+SR, dtype=np.float32)
    for at, c in tr: i0 = int(at*SR); buf[i0:i0+len(c)] += c
    buf = buf[:int(total*SR)]
    out = wave.open('output/voz_quiz_011.wav','wb'); out.setnchannels(1); out.setsampwidth(2); out.setframerate(SR)
    out.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes()); out.close()
    json.dump(marcas, open('data/quiz_011.marcas.json','w'), indent=1); print('gravado')

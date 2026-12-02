import json, numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
from pedalboard import Pedalboard, HighpassFilter, Compressor, Gain, Reverb, Limiter, PeakFilter, LowShelfFilter
VID=sys.argv[1]; SR=24000
k=Kokoro('/home/claude/qf/rig/kokoro.onnx','/home/claude/qf/rig/voices.bin')
V=json.load(open(f'/home/claude/qf/data/{VID}.json'))
def clip(txt,speed):
    s,sr=k.create(txt,voice='pm_alex',speed=speed,lang='pt-br'); s=np.asarray(s,np.float32)
    idx=np.where(np.abs(s)>0.012)[0]; a=max(0,idx[0]-int(.03*sr)); b=min(len(s),idx[-1]+int(.06*sr)); s=s[a:b]
    n=int(.01*sr); s[:n]*=np.linspace(0,1,n); s[-n:]*=np.linspace(1,0,n); return s
HOOK=V['gancho_fala']; CONC=V['conclusao_fala']
LEAD,TAILQ,REV,CONT,GAPQ,GAPO=0.12,0.30,1700,5000,0.12,0.08
def montar(speed):
    h=clip(HOOK,speed); c=clip(CONC,speed); its=[]
    for it in V['conteudo']:
        q=clip(it['pergunta_fala'],speed); ops=[clip('%s, %s.'%('ABC'[i],o),speed) for i,o in enumerate(it['opcoes'])]
        kx='ABC'.index(it['correta']); r=clip('É a %s, %s!'%(it['correta'],it['opcoes'][kx]),speed)
        # posicoes relativas ao inicio da leitura (s)
        pos=LEAD+len(q)/SR+GAPQ; offs=[]
        for o in ops: offs.append(pos); pos+=len(o)/SR+GAPO
        its.append(dict(q=q,ops=ops,r=r,offs=offs,leit=round((pos-GAPO+TAILQ)*1000)))
    return h,c,its
for speed in (1.0,1.04,1.08,1.12,1.16):
    h,c,its=montar(speed)
    ab=round((len(h)/SR+0.30)*1000); fin_min=round((len(c)/SR+0.15+0.35)*1000)
    tot=ab+sum(i['leit'] for i in its)+len(its)*(CONT+REV)+fin_min
    print('velocidade',speed,'total minimo',tot,'leituras',[i['leit'] for i in its],'abertura',ab,'final min',fin_min)
    if tot<=60000: break
fin=60000-(ab+sum(i['leit'] for i in its)+len(its)*(CONT+REV))
print('final_ms',fin,'folga',fin-fin_min)
buf=np.zeros(int(60.0*SR),np.float32)
def put(x,at):
    i=int(at*SR); buf[i:i+len(x)]+=x[:len(buf)-i]
put(h,0.05); pos=ab/1000; marcas={'itens':[]}
for it in its:
    put(it['q'],pos+LEAD)
    for o,off in zip(it['ops'],it['offs']): put(o,pos+off)
    marcas['itens'].append({'leitura_ms':it['leit'],'revelacao_ms':REV,'opcoes_ms':[max(0,round((off-0.06)*1000)) for off in it['offs']]})
    pos+=it['leit']/1000+CONT/1000; put(it['r'],pos+0.08); pos+=REV/1000
put(c,pos+0.15)
marcas['abertura_ms']=ab; marcas['final_ms']=fin
json.dump(marcas,open(f'/home/claude/qf/data/{VID}.marcas.json','w'),indent=1)
board=Pedalboard([HighpassFilter(85),LowShelfFilter(180,gain_db=2.0),PeakFilter(3200,gain_db=2.5,q=0.9),
  Compressor(threshold_db=-21,ratio=3.2,attack_ms=6,release_ms=90),Gain(3),Reverb(room_size=0.07,damping=0.6,wet_level=0.05,dry_level=0.95),Limiter(threshold_db=-1.0)])
out=board(buf.reshape(1,-1),SR)[0]
sf.write(f'/home/claude/qf/voz_{VID}.wav',out,SR)
print('voz gravada %.3f s speed %.2f'%(len(out)/SR,speed))

import json, numpy as np, soundfile as sf, sys, wave
from kokoro_onnx import Kokoro
from pedalboard import Pedalboard, HighpassFilter, Compressor, Gain, Reverb, Limiter, PeakFilter, LowShelfFilter
SR=24000
k=Kokoro('/home/claude/rig/kokoro.onnx','/home/claude/rig/voices.bin')
V=json.load(open('/home/claude/qf/data/quiz_015.json'))
def clip(txt,speed):
    s,sr=k.create(txt,voice='pm_alex',speed=speed,lang='pt-br'); s=np.asarray(s,np.float32)
    idx=np.where(np.abs(s)>0.012)[0]; a=max(0,idx[0]-int(.03*sr)); b=min(len(s),idx[-1]+int(.06*sr)); s=s[a:b]
    n=int(.01*sr); s[:n]*=np.linspace(0,1,n); s[-n:]*=np.linspace(1,0,n); return s
HOOK='Aposto que você erra pelo menos uma sobre o Brasil. Prove que estou errado!'
CONC='Compartilhe este quiz e descubra quem entre os seus amigos acerta mais!'
def montar(speed):
    h=clip(HOOK,speed); c=clip(CONC,speed)
    qs=[clip(it['narracao'],speed) for it in V['conteudo']]
    rs=[]
    for it in V['conteudo']:
        kx='ABC'.index(it['correta']); rs.append(clip('É a %s, %s!'%(it['correta'],it['opcoes'][kx]),speed))
    return h,c,qs,rs
LEAD,TAILQ,REV,CONT=0.12,0.30,1700,5000
for speed in (1.0,1.04,1.08,1.12):
    h,c,qs,rs=montar(speed)
    ab=round((len(h)/SR+0.30)*1000)
    leit=[round((len(q)/SR+LEAD+TAILQ)*1000) for q in qs]
    fin_min=round((len(c)/SR+0.15+0.35)*1000)
    tot=ab+sum(leit)+len(leit)*(CONT+REV)+fin_min
    print('velocidade',speed,'total minimo',tot,'ms | abertura',ab,'leituras',leit,'final min',fin_min)
    if tot<=60000: break
fin=60000-(ab+sum(leit)+len(leit)*(CONT+REV))
print('final_ms',fin,'(folga no fim: %d ms)'%(fin-fin_min))
buf=np.zeros(int(60.0*SR),np.float32)
def put(x,at):
    i=int(at*SR); buf[i:i+len(x)]+=x[:len(buf)-i]
put(h,0.05); pos=ab/1000; marcas={'itens':[]}
for q,r,l in zip(qs,rs,leit):
    put(q,pos+LEAD); pos+=l/1000; pos+=CONT/1000; put(r,pos+0.08); pos+=REV/1000
    marcas['itens'].append({'leitura_ms':l,'revelacao_ms':REV})
put(c,pos+0.15)
marcas['abertura_ms']=ab; marcas['final_ms']=fin
json.dump(marcas,open('/home/claude/qf/data/quiz_015.marcas.json','w'),indent=1)
# tratamento profissional da voz
board=Pedalboard([HighpassFilter(85),LowShelfFilter(180,gain_db=2.0),PeakFilter(3200,gain_db=2.5,q=0.9),
  Compressor(threshold_db=-21,ratio=3.2,attack_ms=6,release_ms=90),Gain(3),Reverb(room_size=0.07,damping=0.6,wet_level=0.05,dry_level=0.95),Limiter(threshold_db=-1.0)])
out=board(buf.reshape(1,-1),SR)[0]
sf.write('/home/claude/qf/voz_quiz_015.wav',out,SR)
print('voz gravada, duracao %.3f s, speed %.2f'%(len(out)/SR,speed))

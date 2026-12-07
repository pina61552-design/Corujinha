import cv2, numpy as np, json, subprocess, sys, math, random, soundfile as sf
import render as R
import render2 as R2
R2.MOUTH=[R.ref,(0.8*R2.HALF+0.2*R.ref).astype(np.float32),(0.5*R2.HALF+0.5*R2.WIDE).astype(np.float32)]   # boca mais contida
import os
Q=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out')
random.seed(5); FPS=30
if os.environ.get('FORMATO')=='16x9':
    SC=0.25; X0,Y0,CW,CH=1440,660,480,420        # 16:9: busto no canto inferior direito (abaixo do relogio)
    OX=250-SC*576; OY=(705-Y0)-SC*325
else:
    SC=0.42; X0,Y0,CW,CH=0,1050,1080,870        # recorte do ecra onde vive o Corujinha (vertical)
    OX=850-SC*576; OY=(1290-Y0)-SC*325
TL=json.load(open(os.path.join(Q,'timeline.json'))); N=int(TL['duracao_ms']/1000*FPS)
# ---- boca: envelope da voz + formas do Rhubarb (lead 0)
def envelope():
    a,sr=sf.read(os.path.join(Q,'voz.wav')); a=a if a.ndim==1 else a.mean(1)
    e=np.zeros(N,np.float32)
    for i in range(N):
        c=int(i/FPS*sr); w=int(sr*0.04); seg=a[max(0,c-w):c+w]; e[i]=np.sqrt(np.mean(seg**2)) if len(seg)>10 else 0
    return np.clip(e/np.percentile(e[e>0.003],92),0,1.4)
def shapes():
    s=['X']*N
    for c in json.load(open(os.path.join(Q,'fala.json')))['mouthCues']:
        for i in range(int(c['start']*FPS),min(N,max(int(c['end']*FPS),int(c['start']*FPS)+1))): s[i]=c['value']
    return s
e=envelope(); sh=shapes(); st=np.zeros(N,int); cur=0; since=9; run2=0; cool=9
for i in range(N):
    if e[i]<0.18 or sh[i] in ('X','A'): t=0
    elif sh[i]=='G' and e[i]<0.7: t=0
    elif e[i]>0.88 and sh[i] in ('C','D') and cool>=5: t=2     # so os picos fortes abrem bem, e raramente
    elif e[i]<0.30 and sh[i] not in ('C','D','E'): t=0
    else: t=1
    if t==2 and run2>=3: t=1                                    # nunca fica bem aberta mais de 3 fotogramas (0,1 s)
    if t!=cur and since<2: t=cur
    if abs(t-cur)==2: t=1
    if t!=cur: cur=t; since=0
    else: since+=1
    run2=run2+1 if cur==2 else 0
    cool=0 if (cur!=2 and run2==0 and st[i-1]==2) else (cool+1 if cur!=2 else cool)
    st[i]=cur
# ---- fase por fotograma
fase=['n']*N; ini=[0]*N
for f in TL['fases']:
    for i in range(int(f['ini']/1000*FPS),min(N,int(f['fim']/1000*FPS))): fase[i]=f['tipo']; ini[i]=f['ini']/1000*FPS
# ---- piscadas (aleatorias, mais frequentes ao falar) e olhar por fase
bl=np.zeros(N,np.float32); prof=[0.5,1,1,0.55,0.15]; t0=0.9
while t0<N/FPS-1:
    i0=int(t0*FPS)
    for j,v in enumerate(prof):
        if i0+j<N: bl[i0+j]=max(bl[i0+j],v)
    t0+=random.uniform(2.2,4.4)
gz=np.zeros((N,2),np.float32); curg=np.zeros(2); targ=np.zeros(2); nxt=0
for i in range(N):
    if i>=nxt:
        if fase[i]=='contagem': targ=np.array([random.uniform(-7,-2),random.uniform(-7,-4)]); nxt=i+int(random.uniform(.6,1.1)*FPS)   # a pensar: olha para cima
        else: targ=np.array([random.uniform(-6,6),random.uniform(-4,3)]); nxt=i+int(random.uniform(.9,2.2)*FPS)
    curg+=(targ-curg)*0.28; gz[i]=curg
# ---- cabeca com molas e reacoes por fase
hd=np.zeros((N,4),np.float32); ty=vy=rt=vr=sc=vs=tx=vx=0.0; tilt_t=tilt=0.0; nextt=0; prev=0; pf='n'
for i in range(N):
    t=i/FPS
    if i>=nextt: tilt_t=random.uniform(-2.4,2.4); nextt=i+int(random.uniform(.8,1.6)*FPS)
    if fase[i]=='contagem': tilt_t=-3.2 if (i//45)%2==0 else 2.4          # pensativo
    tilt+=(tilt_t-tilt)*0.05
    if st[i]==2 and prev<2: vy+=random.uniform(1.8,3.0); vr+=random.uniform(-.25,.25); vs+=.0016
    prev=st[i]
    if fase[i]!=pf:
        if fase[i]=='revelacao': vy-=7; vs+=.006; vr+=random.choice([-1,1])*0.9          # festa: salto e abanao
        if fase[i]=='abertura' or fase[i]=='final': vs+=.003
        pf=fase[i]
    vy+=-ty*0.16-vy*0.30; ty+=vy; vr+=-rt*0.12-vr*0.28; rt+=vr; vs+=-sc*0.2-vs*0.35; sc+=vs
    o=st[i]/2.0
    hd[i]=[7*math.sin(2*math.pi*.23*t+.6)+tilt*4, 5*math.sin(2*math.pi*.31*t)+ty+2*o, 1.1*math.sin(2*math.pi*.19*t+1)+tilt*.7+rt, 1+.006*o+sc]
def mat(c,ang,sc,tx,ty):
    M=cv2.getRotationMatrix2D(c,ang,sc); M[:,2]+=[tx,ty]
    M3=np.vstack([M,[0,0,1]]); S3=np.array([[SC,0,OX],[0,SC,OY],[0,0,1]]); return (S3@M3)[:2]
def frame(i):
    face=R.ref.copy()
    er=R.ref[R.EY0:R.EY1,R.EX0:R.EX1]
    sh_=cv2.warpAffine(er,np.float32([[1,0,gz[i][0]],[0,1,gz[i][1]]]),(R.EX1-R.EX0,R.EY1-R.EY0),borderMode=cv2.BORDER_REFLECT)
    face[R.EY0:R.EY1,R.EX0:R.EX1]=er*(1-R.eg)+sh_*R.eg
    if bl[i]>.01:
        c=face[R.EY0:R.EY1,R.EX0:R.EX1]; w=R.eb*bl[i]; face[R.EY0:R.EY1,R.EX0:R.EX1]=c*(1-w)+R.blink[R.EY0:R.EY1,R.EX0:R.EX1]*w
    mi=R2.MOUTH[st[i]][R.MY0:R.MY1,R.MX0:R.MX1]; c=face[R.MY0:R.MY1,R.MX0:R.MX1]; face[R.MY0:R.MY1,R.MX0:R.MX1]=c*(1-R.mm)+mi*R.mm
    head=R.rgba(face,R.alpha*R.head_m)
    br=1+.007*math.sin(2*math.pi*.4*i/FPS)
    Mb=mat((576.,2048.),0,br,hd[i][0]*.2,hd[i][1]*.25); Mh=mat(R.PIV,hd[i][2],hd[i][3],hd[i][0],hd[i][1])
    acc=np.zeros((CH,CW,4),np.float32)
    for L,M in ((R.body_L,Mb),(head,Mh)):
        w=cv2.warpAffine(L,M,(CW,CH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        if L is R.body_L:
            sha=cv2.GaussianBlur(w[...,3],(0,0),14); sha=np.roll(sha,10,axis=0)*0.38; sha[:12]=0
            acc[...,3]=np.maximum(acc[...,3],sha)           # sombra suave por baixo (so alfa, rgb preto)
        a=w[...,3:4]; acc[...,:3]=w[...,:3]+(1-a)*acc[...,:3]; acc[...,3:4]=a+(1-a)*acc[...,3:4]
    a=np.clip(acc[...,3:4],1e-4,1); rgb=np.clip(acc[...,:3]/a,0,255)
    return np.dstack([rgb,a*255]).astype(np.uint8)
if __name__=='__main__':
    print('estados',[int((st==k).sum()) for k in range(3)],'frames',N)
    if sys.argv[1]=='test':
        for nm,i in (('a',60),('b',700),('c',1500)):
            i=min(i,N-1); f=frame(i); bg=np.full((CH,CW,3),(150,60,110),np.uint8); al=f[...,3:4]/255.
            cv2.imwrite(f'owl_{nm}.png',(f[...,:3]*al+bg*(1-al)).astype(np.uint8)); print(nm,i,fase[i],st[i])
    else:   # overlay BASE.mp4 SAIDA.mp4 DE_s ATE_s : poe o Corujinha animado por cima de um troco
        base,out,de,ate=sys.argv[2],sys.argv[3],float(sys.argv[4]),float(sys.argv[5])
        a,b=int(round(de*FPS)),min(N,int(round(ate*FPS)))
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-i',base,'-f','rawvideo','-pix_fmt','bgra','-s',f'{CW}x{CH}','-r','30','-i','-',
          '-filter_complex',f'[0:v][1:v]overlay={X0}:{Y0}:format=auto:shortest=1,format=yuv420p[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','20',
          '-movflags','+faststart',out],stdin=subprocess.PIPE)
        for i in range(a,b):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait(); print('overlay ok',a,b)

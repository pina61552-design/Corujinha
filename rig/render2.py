import cv2, numpy as np, json, subprocess, sys, math, random, soundfile as sf
import render as R
random.seed(11)
FPS=R.FPS
# 1) alinhamento local do bico superior: o bico de cima fica parado, so a mandibula muda
def local_fix(img):
    x0,y0,x1,y1=450,925,710,1065
    a=cv2.cvtColor(R.ref,cv2.COLOR_BGR2GRAY)[y0:y1,x0:x1]/255.0
    b=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[y0:y1,x0:x1]/255.0
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.5); b=cv2.GaussianBlur(b.astype(np.float32),(0,0),1.5)
    w=np.eye(2,3,dtype=np.float32)
    cc,w=cv2.findTransformECC(a,b,w,cv2.MOTION_TRANSLATION,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-7),None,5)
    out=cv2.warpAffine(img,w,(R.W,R.H),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    print('ajuste local bico: dx,dy=',w[0,2].round(2),w[1,2].round(2),'cc=%.3f'%cc)
    return out
HALF=local_fix(R.half); WIDE=local_fix(R.wide)
MOUTH=[R.ref,HALF,WIDE]
# 2) estados da boca: envelope do audio + formas do Rhubarb
def envelope(n,lead):
    a,sr=sf.read('fala.wav'); a=a if a.ndim==1 else a.mean(1)
    e=np.zeros(n,np.float32)
    for i in range(n):
        t=i/FPS-lead; c=int(t*sr); w=int(sr*0.04)
        seg=a[max(0,c-w):max(0,c+w)]
        e[i]=np.sqrt(np.mean(seg**2)) if len(seg)>10 else 0
    e=e/np.percentile(e[e>0.002],92)
    return np.clip(e,0,1.4)
def shape_track(n,lead):
    cues=json.load(open('fala.json'))['mouthCues']; s=['X']*n
    for c in cues:
        for i in range(int((c['start']+lead)*FPS),min(n,max(int((c['end']+lead)*FPS),int((c['start']+lead)*FPS)+1))): s[i]=c['value']
    return s
def states(n,lead):
    e=envelope(n,lead); sh=shape_track(n,lead); st=np.zeros(n,int); cur=0; since=9
    for i in range(n):
        if e[i]<0.12 or sh[i] in ('X','A'): tgt=0
        elif sh[i]=='G' and e[i]<0.6: tgt=0
        elif e[i]>0.60 or (sh[i] in ('C','D') and e[i]>0.35): tgt=2
        else: tgt=1
        if tgt!=cur and since<2: tgt=cur           # nada muda em menos de 2 fotogramas
        if abs(tgt-cur)==2: tgt=1                  # fechado<->aberto passa pela meia-abertura
        if tgt!=cur: cur=tgt; since=0
        else: since+=1
        st[i]=cur
    return st,e
def build(dur,lead):
    n=int(dur*FPS); st,e=states(n,lead)
    o0,bl,gz,hd=R.build_tracks(dur,R.load_cues(lead))   # piscar, olhar (reutiliza)
    o=st/2.0
    # cabeca: molas, batida quando a boca abre bem
    hd=np.zeros((n,4),np.float32); ty=vy=rt=vr=sc=vs=0.0; tilt_t=tilt=0.0; nextt=0; prev=0
    for i in range(n):
        t=i/FPS
        if i>=nextt: tilt_t=random.uniform(-2.4,2.4); nextt=i+int(random.uniform(0.8,1.6)*FPS)
        tilt+=(tilt_t-tilt)*0.05
        if st[i]==2 and prev<2: vy+=random.uniform(1.8,3.0); vr+=random.uniform(-0.25,0.25); vs+=0.0016
        prev=st[i]
        vy+=-ty*0.16-vy*0.30; ty+=vy
        vr+=-rt*0.12-vr*0.28; rt+=vr
        vs+=-sc*0.2-vs*0.35; sc+=vs
        hd[i]=[7*math.sin(2*math.pi*0.23*t+0.6)+tilt*4, 5*math.sin(2*math.pi*0.31*t)+ty+2*o[i], 1.1*math.sin(2*math.pi*0.19*t+1)+tilt*0.7+rt, 1+0.006*o[i]+sc]
    return st,bl,gz,hd
def frame(i,st,bl,gz,hd,t):
    face=R.ref.copy()
    er=R.ref[R.EY0:R.EY1,R.EX0:R.EX1]
    sh=cv2.warpAffine(er,np.float32([[1,0,gz[i][0]],[0,1,gz[i][1]]]),(R.EX1-R.EX0,R.EY1-R.EY0),borderMode=cv2.BORDER_REFLECT)
    face[R.EY0:R.EY1,R.EX0:R.EX1]=er*(1-R.eg)+sh*R.eg
    if bl[i]>0.01:
        cur=face[R.EY0:R.EY1,R.EX0:R.EX1]; w=R.eb*bl[i]
        face[R.EY0:R.EY1,R.EX0:R.EX1]=cur*(1-w)+R.blink[R.EY0:R.EY1,R.EX0:R.EX1]*w
    mi=MOUTH[st[i]][R.MY0:R.MY1,R.MX0:R.MX1]; cur=face[R.MY0:R.MY1,R.MX0:R.MX1]
    face[R.MY0:R.MY1,R.MX0:R.MX1]=cur*(1-R.mm)+mi*R.mm
    head_L=R.rgba(face,R.alpha*R.head_m)
    br=1+0.007*math.sin(2*math.pi*0.4*t)
    Mb=R.mat((576.0,2048.0),0,br,hd[i][0]*0.2,hd[i][1]*0.25)
    Mh=R.mat(R.PIV,hd[i][2],hd[i][3],hd[i][0],hd[i][1])
    bg=R.bg_at(t)
    for L,M in ((R.body_L,Mb),(head_L,Mh)):
        w=R.warp(L,M); a=w[...,3:4]; bg=w[...,:3]+(1-a)*bg
    return np.clip(bg,0,255).astype(np.uint8)
if __name__=='__main__':
    lead,tail=0.4,0.5
    a,sr=sf.read('fala.wav'); dur=len(a)/sr+lead+tail
    st,bl,gz,hd=build(dur,lead)
    print('estados  fechada/meia/aberta (fotogramas):',[int((st==k).sum()) for k in range(3)],'de',len(st))
    changes=int((np.diff(st)!=0).sum()); print('mudancas de boca:',changes,'=> ~%.1f por segundo'%(changes/dur))
    if sys.argv[1]=='test':
        idx=list(range(40,64)); tiles=[]
        for i in idx:
            f=frame(i,st,bl,gz,hd,i/FPS); c=cv2.resize(f[900:1200,250:850],None,fx=.4,fy=.4)
            cv2.putText(c,f'{i} s={st[i]}',(4,14),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1); tiles.append(c)
        cv2.imwrite('mouth_seq2.png',np.vstack([np.hstack(tiles[r*6:(r+1)*6]) for r in range(4)]))
    else:
        n=int(dur*FPS)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','fala_pad.wav',
            '-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','corujinha_teste2.mp4'],stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write(frame(i,st,bl,gz,hd,i/FPS).tobytes())
        p.stdin.close(); p.wait(); print('ok',n)

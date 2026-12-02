import cv2, numpy as np, json, subprocess, sys, math, random, soundfile as sf
random.seed(7); np.random.seed(7)
FPS=30; OW,OH=1080,1920; S=OW/1152.0
ref=cv2.imread('al_ref.png').astype(np.float32)
half=cv2.imread('al_half.png').astype(np.float32)
wide=cv2.imread('al_wide.png').astype(np.float32)
blink=cv2.imread('al_blink.png').astype(np.float32)
alpha=cv2.imread('alpha.png',0).astype(np.float32)/255
H,W=ref.shape[:2]
yy=np.arange(H,dtype=np.float32)[:,None]
head_m=np.clip((1330-yy)/140,0,1)*np.ones((1,W),np.float32)
body_m=np.clip((yy-980)/200,0,1)*np.ones((1,W),np.float32)
# premultiplicados
def rgba(img,a): return np.dstack([img*a[...,None],a])
body_L=rgba(ref,alpha*body_m)
# --- mascaras de ROI
def ell(shape,c,rx,ry,sig):
    m=np.zeros(shape,np.float32); cv2.ellipse(m,(int(c[0]),int(c[1])),(int(rx),int(ry)),0,0,360,1,-1)
    return cv2.GaussianBlur(m,(0,0),sig)
MX0,MY0,MX1,MY1=330,900,830,1300
mm=ell((MY1-MY0,MX1-MX0),(248,200),185,165,14)[...,None]
EX0,EY0,EX1,EY1=150,700,1000,1030
eb=np.maximum(ell((EY1-EY0,EX1-EX0),(228,160),150,120,14),ell((EY1-EY0,EX1-EX0),(628,160),150,120,14))[...,None]
eg=np.maximum(ell((EY1-EY0,EX1-EX0),(228,160),105,92,10),ell((EY1-EY0,EX1-EX0),(628,160),105,92,10))[...,None]
# --- fundo bokeh
def make_bg():
    top=np.array([205,120,150],np.float32); bot=np.array([225,160,175],np.float32)  # BGR (violeta)
    g=np.linspace(0,1,OH,dtype=np.float32)[:,None,None]
    bg=(top*(1-g)+bot*g)*np.ones((1,OW,1),np.float32)
    return bg
BG=make_bg()
circles=[(random.uniform(0,OW),random.uniform(0,OH),random.uniform(90,230),random.uniform(0.04,0.09),random.uniform(-14,14),random.uniform(-10,10)) for _ in range(14)]
def bg_at(t):
    b=BG.copy(); ov=np.zeros((OH,OW),np.float32)
    for (x,y,r,a,vx,vy) in circles:
        cx=(x+vx*t)%OW; cy=(y+vy*t)%OH
        cv2.circle(ov,(int(cx),int(cy)),int(r),a,-1)
    ov=cv2.GaussianBlur(ov,(0,0),22)
    return b+ov[...,None]*255*0.9
# --- animacao
def load_cues(lead):
    c=json.load(open('fala.json'))['mouthCues']
    val={'X':0,'A':0.0,'B':0.55,'C':0.85,'D':1.0,'E':0.75,'F':0.62,'G':0.25,'H':0.8}
    return [(x['start']+lead,x['end']+lead,val[x['value']]) for x in c]
def build_tracks(dur,cues):
    n=int(dur*FPS)
    tgt=np.zeros(n,np.float32)
    for s,e,v in cues:
        tgt[int(s*FPS):max(int(e*FPS),int(s*FPS)+1)]=v
    o=np.zeros(n,np.float32); cur=0
    for i in range(n):
        k=0.85 if tgt[i]>cur else 0.5
        cur+=(tgt[i]-cur)*k; o[i]=cur
    # piscadas
    bl=np.zeros(n,np.float32)
    prof=[0.5,1,1,0.55,0.15]
    for t0 in [1.1,2.9,4.4,4.75,6.6]:
        i0=int(t0*FPS)
        for j,v in enumerate(prof):
            if i0+j<n: bl[i0+j]=max(bl[i0+j],v)
    # olhar
    gz=np.zeros((n,2),np.float32); cur=np.zeros(2); targ=np.zeros(2); nxt=0
    for i in range(n):
        if i>=nxt:
            targ=np.array([random.uniform(-7,7),random.uniform(-5,4)]); nxt=i+int(random.uniform(0.9,2.2)*FPS)
        cur+=(targ-cur)*0.28; gz[i]=cur
    # cabeca: molas + batidas nas silabas
    hd=np.zeros((n,4),np.float32) # tx,ty,rot,scale
    ty=0;vy=0;rt=0;vr=0;sc=0;vs=0; tilt_t=0; tilt=0; nextt=0; prev=0
    for i in range(n):
        t=i/FPS
        if i>=nextt:
            tilt_t=random.uniform(-2.6,2.6); nextt=i+int(random.uniform(0.7,1.5)*FPS)
        tilt+=(tilt_t-tilt)*0.06
        if o[i]>0.55 and prev<=0.55:       # batida de silaba
            vy+=random.uniform(2.0,3.4); vr+=random.uniform(-0.28,0.28); vs+=0.0018
        prev=o[i]
        for_ty=-ty*0.16-vy*0.30; vy+=for_ty; ty+=vy
        for_rt=-rt*0.12-vr*0.28; vr+=for_rt; rt+=vr
        for_sc=-sc*0.2-vs*0.35; vs+=for_sc; sc+=vs
        idle_x=7*math.sin(2*math.pi*0.23*t+0.6); idle_y=5*math.sin(2*math.pi*0.31*t)
        idle_r=1.1*math.sin(2*math.pi*0.19*t+1.0)
        hd[i]=[idle_x+tilt*4, idle_y+ty+3*o[i], idle_r+tilt*0.7+rt, 1+0.010*o[i]+sc]
    return o,bl,gz,hd
def warp(layer,M,out=(OW,OH)):
    return cv2.warpAffine(layer,M,out,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def mat(center,ang,sc,tx,ty):
    M=cv2.getRotationMatrix2D(center,ang,sc); M[:,2]+=[tx,ty]
    M3=np.vstack([M,[0,0,1]]); S3=np.diag([S,S,1.0])
    return (S3@M3)[:2]
PIV=(576.0,1340.0)
def frame(i,o,bl,gz,hd,t):
    # rosto composto
    face=ref.copy()
    # olhar (ref deslocado)
    if True:
        er=ref[EY0:EY1,EX0:EX1]
        sh=cv2.warpAffine(er,np.float32([[1,0,gz[i][0]],[0,1,gz[i][1]]]),(EX1-EX0,EY1-EY0),borderMode=cv2.BORDER_REFLECT)
        face[EY0:EY1,EX0:EX1]=er*(1-eg)+sh*eg
    if bl[i]>0.01:
        cur=face[EY0:EY1,EX0:EX1]; bi=blink[EY0:EY1,EX0:EX1]
        w=eb*bl[i]; face[EY0:EY1,EX0:EX1]=cur*(1-w)+bi*w
    # boca
    o_=float(np.clip(o[i],0,1))
    if o_<=0.5:
        a=o_/0.5; mi=ref[MY0:MY1,MX0:MX1]*(1-a)+half[MY0:MY1,MX0:MX1]*a
    else:
        a=(o_-0.5)/0.5; mi=half[MY0:MY1,MX0:MX1]*(1-a)+wide[MY0:MY1,MX0:MX1]*a
    cur=face[MY0:MY1,MX0:MX1]; face[MY0:MY1,MX0:MX1]=cur*(1-mm)+mi*mm
    head_L=rgba(face,alpha*head_m)
    # corpo: respiração + seguimento lento
    br=1+0.007*math.sin(2*math.pi*0.4*t)
    Mb=mat((576.0,2048.0),0,br,hd[i][0]*0.2,hd[i][1]*0.25)
    Mh=mat(PIV,hd[i][2],hd[i][3],hd[i][0],hd[i][1])
    bg=bg_at(t)
    for L,M in ((body_L,Mb),(head_L,Mh)):
        w=warp(L,M); a=w[...,3:4]
        bg=w[...,:3]+(1-a)*bg
    return np.clip(bg,0,255).astype(np.uint8)
if __name__=='__main__':
    mode=sys.argv[1]
    lead,tail=0.4,0.5
    a,sr=sf.read('fala.wav'); pad=np.zeros(int(sr*lead)); padt=np.zeros(int(sr*tail))
    sf.write('fala_pad.wav',np.concatenate([pad,a,padt]),sr)
    dur=len(a)/sr+lead+tail
    cues=load_cues(lead); o,bl,gz,hd=build_tracks(dur,cues)
    if mode=='test':
        idx=[int(x*FPS) for x in (0.2,1.2,1.9,2.4,3.3,5.0)]
        fr=[]
        for i in idx:
            f=frame(i,o,bl,gz,hd,i/FPS); fr.append(cv2.resize(f,None,fx=.4,fy=.4))
        cv2.imwrite('test_frames.png',np.hstack(fr)); print('o',[round(float(o[i]),2) for i in idx],'bl',[round(float(bl[i]),2) for i in idx])
    else:
        n=int(dur*FPS)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-i','fala_pad.wav',
            '-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','corujinha_teste.mp4'],stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(frame(i,o,bl,gz,hd,i/FPS).tobytes())
        p.stdin.close(); p.wait(); print('ok',n,'frames')

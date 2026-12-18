import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FBI="/usr/share/fonts/truetype/google-fonts/Poppins-BoldItalic.ttf"
S=2
def F(sz,it=False): return ImageFont.truetype(FBI if it else FB, int(sz*S))
def grad(w,h,c1,c2,vertical=True):
    im=Image.new("RGB",(w,h),c1); d=ImageDraw.Draw(im)
    n=h if vertical else w
    for i in range(n):
        t=i/n; c=tuple(int(c1[k]+(c2[k]-c1[k])*t) for k in range(3))
        d.line([(0,i),(w,i)] if vertical else [(i,0),(i,h)],fill=c)
    return im
def radial(w,h,cin,cout,cx=None,cy=None):
    cx=cx if cx is not None else w//2; cy=cy if cy is not None else h//2
    small=Image.new("RGB",(w//8,h//8)); px=small.load(); R=math.hypot(max(cx,w-cx),max(cy,h-cy))/8
    for x in range(small.width):
        for y in range(small.height):
            t=min(1,math.hypot(x-cx/8,y-cy/8)/R); px[x,y]=tuple(int(cin[k]+(cout[k]-cin[k])*t) for k in range(3))
    return small.resize((w,h),Image.BICUBIC)
def text(im,xy,s,sz,fill=(255,255,255),stroke=(0,0,0),sw=8,anchor="mm",it=False,shadow=True,rot=0):
    f=F(sz,it); 
    if rot:
        L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
        if shadow: d.text((xy[0]*S+6*S,xy[1]*S+8*S),s,font=f,fill=(0,0,0,150),anchor=anchor,stroke_width=sw*S,stroke_fill=(0,0,0,150))
        d.text((xy[0]*S,xy[1]*S),s,font=f,fill=fill,anchor=anchor,stroke_width=sw*S,stroke_fill=stroke)
        L=L.rotate(rot,center=(xy[0]*S,xy[1]*S),resample=Image.BICUBIC); im.paste(L,(0,0),L); return
    d=ImageDraw.Draw(im)
    if shadow: d.text((xy[0]*S+6*S,xy[1]*S+8*S),s,font=f,fill=(0,0,0),anchor=anchor,stroke_width=sw*S,stroke_fill=(0,0,0))
    d.text((xy[0]*S,xy[1]*S),s,font=f,fill=fill,anchor=anchor,stroke_width=sw*S,stroke_fill=stroke)
def base(w,h,bg): 
    im=bg.resize((w*S,h*S)) if bg.size!=(w*S,h*S) else bg
    return im
def stars(im,n,seed=1):
    r=random.Random(seed); d=ImageDraw.Draw(im)
    for _ in range(n):
        x=r.randint(0,im.width); y=r.randint(0,im.height); s=r.choice([2,3,4,6])*S//2
        d.ellipse([x-s,y-s,x+s,y+s],fill=(255,255,255))
def glow(im,fn,rad=30):
    L=Image.new("RGBA",im.size,(0,0,0,0)); fn(ImageDraw.Draw(L)); b=L.filter(ImageFilter.GaussianBlur(rad*S)); im.paste(b,(0,0),b); im.paste(L,(0,0),L)
def planet(im,cx,cy,r,c1,c2,ring=(255,220,150),bands=True):
    cx*=S;cy*=S;r*=S
    def back(d): d.arc([cx-int(r*1.9),cy-int(r*0.45),cx+int(r*1.9),cy+int(r*0.45)],180,360,fill=ring+(255,),width=int(r*0.16))
    L=Image.new("RGBA",im.size,(0,0,0,0)); back(ImageDraw.Draw(L)); L=L.rotate(-18,center=(cx,cy),resample=Image.BICUBIC); im.paste(L,(0,0),L)
    sph=radial(2*r,2*r,c1,c2,int(r*0.7),int(r*0.6)).convert("RGBA")
    m=Image.new("L",(2*r,2*r),0); ImageDraw.Draw(m).ellipse([0,0,2*r-1,2*r-1],fill=255)
    if bands:
        bd=ImageDraw.Draw(sph)
        for i in range(5):
            y=int(r*(0.4+i*0.3)); bd.rectangle([0,y,2*r,y+int(r*0.08)],fill=(255,255,255,40))
    im.paste(sph,(cx-r,cy-r),m)
    L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L); d.arc([cx-int(r*1.9),cy-int(r*0.45),cx+int(r*1.9),cy+int(r*0.45)],0,180,fill=ring+(255,),width=int(r*0.16))
    L=L.rotate(-18,center=(cx,cy),resample=Image.BICUBIC); im.paste(L,(0,0),L)
def out(im,w,h,name):
    im=im.resize((w,h),Image.LANCZOS); im.save(f"/home/claude/min/{name}.png"); return im
def badge(im,x,y,s,sz,col,fc=(255,255,255)):
    d=ImageDraw.Draw(im); w=int(F(sz).getlength(s))+40*S
    d.rounded_rectangle([x*S-w//2,y*S-sz*S//2-14*S,x*S+w//2,y*S+sz*S//2+14*S],radius=20*S,fill=col,outline=(255,255,255),width=5*S)
    d.text((x*S,y*S),s,font=F(sz),fill=fc,anchor="mm")

W,H=1280,720
T={}
# 1 SOMBRA
def sombra():
    im=base(W,H,radial(W*S,H*S,(150,60,220),(25,5,60),W*S//2,H*S//2)); stars(im,60,3)
    def spot(d): d.polygon([(W*S//2-120*S,0),(W*S//2+120*S,0),(W*S//2+520*S,H*S),(W*S//2-520*S,H*S)],fill=(255,255,255,40))
    glow(im,spot,20)
    # silhouette elefante simples
    sil=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(sil); c=(8,4,20,255)
    d.ellipse([330*S,250*S,820*S,560*S],fill=c); d.ellipse([700*S,180*S,950*S,420*S],fill=c)
    d.polygon([(880*S,330*S),(980*S,330*S),(1010*S,560*S),(940*S,560*S),(920*S,420*S)],fill=c)
    for x in (380,500,690,770): d.rectangle([x*S,480*S,(x+70)*S,640*S],fill=c)
    d.ellipse([620*S,200*S,760*S,380*S],fill=c)
    im.paste(sil,(0,0),sil)
    def rim(d): d.ellipse([330*S,250*S,820*S,560*S],outline=(255,120,255,255),width=6*S)
    glow(im,rim,12)
    text(im,(1000,160),"?",200,(255,230,80),(60,0,80),10,rot=-12)
    text(im,(640,70),"QUEM É ESSE ANIMAL?",64,(255,255,255),(90,0,140),10)
    badge(im,640,670,"ADIVINHA PELA SOMBRA",34,(255,60,120)); return out(im,W,H,"m_sombra")
# 2 ZOOM
def zoom():
    im=base(W,H,grad(W*S,H*S,(255,170,40),(255,70,90),False))
    d=ImageDraw.Draw(im)
    for i in range(0,60):
        a=i*6; d.pieslice([-300*S,-600*S,1580*S,1320*S],a,a+3,fill=(255,255,255)) if False else None
    cx,cy,R=640,370,300
    # padrão penas/ondas ampliado
    pat=Image.new("RGB",(2*R*S,2*R*S),(255,120,170)); pd=ImageDraw.Draw(pat)
    for k in range(14):
        pd.arc([-200*S+k*60*S,-100*S+k*10*S,500*S+k*60*S,700*S],200,340,fill=(255,200,220),width=26*S)
        pd.ellipse([(k*70)*S,(k*37%500)*S,(k*70+60)*S,(k*37%500+60)*S],fill=(255,90,140))
    m=Image.new("L",pat.size,0); ImageDraw.Draw(m).ellipse([0,0,pat.width-1,pat.height-1],fill=255)
    def sh(dd): dd.ellipse([(cx-R)*S-10*S,(cy-R)*S+20*S,(cx+R)*S+10*S,(cy+R)*S+40*S],fill=(0,0,0,150))
    glow(im,sh,18); im.paste(pat,((cx-R)*S,(cy-R)*S),m)
    d=ImageDraw.Draw(im); d.ellipse([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],outline=(40,40,60),width=26*S)
    d.line([(cx+R*0.71)*S,(cy+R*0.71)*S,(cx+R*1.35)*S,(cy+R*1.35)*S],fill=(40,40,60),width=46*S)
    text(im,(190,150),"ZOOM!",110,(255,255,255),(160,20,60),10,rot=10)
    text(im,(1090,130),"QUE\nANIMAL\nÉ?",58,(255,255,80),(120,30,0),8,rot=-6)
    return out(im,W,H,"m_zoom")
# 3 BANDEIRAS
def flag(w,h,kind):
    f=Image.new("RGB",(w,h)); d=ImageDraw.Draw(f)
    if kind=="br":
        d.rectangle([0,0,w,h],fill=(0,155,58)); d.polygon([(w//2,int(h*.1)),(int(w*.9),h//2),(w//2,int(h*.9)),(int(w*.1),h//2)],fill=(255,223,0)); d.ellipse([w//2-h//4,h//2-h//4,w//2+h//4,h//2+h//4],fill=(0,39,118))
    if kind=="fr":
        for i,c in enumerate([(0,35,149),(255,255,255),(237,41,57)]): d.rectangle([i*w//3,0,(i+1)*w//3,h],fill=c)
    if kind=="de":
        for i,c in enumerate([(0,0,0),(221,0,0),(255,206,0)]): d.rectangle([0,i*h//3,w,(i+1)*h//3],fill=c)
    if kind=="jp":
        d.rectangle([0,0,w,h],fill=(255,255,255)); d.ellipse([w//2-h//3,h//2-h//3,w//2+h//3,h//2+h//3],fill=(188,0,45))
    return f
def bandeiras():
    im=base(W,H,grad(W*S,H*S,(20,60,160),(10,20,70)))
    d=ImageDraw.Draw(im)
    for k,(kind,x,y,rot) in enumerate([("br",260,260,-9),("fr",640,200,5),("de",1010,270,-5),("jp",520,500,7)]):
        w,h=(440,290) if k!=3 else (400,260)
        f=flag(w*S,h*S,kind).convert("RGBA"); fm=Image.new("RGBA",(w*S+60*S,h*S+60*S),(0,0,0,0)); fd=ImageDraw.Draw(fm)
        fd.rectangle([0,0,w*S+60*S,h*S+60*S],fill=(255,255,255,255)); fm.paste(f,(30*S,30*S))
        fm=fm.rotate(rot,expand=True,resample=Image.BICUBIC)
        sh=Image.new("RGBA",fm.size,(0,0,0,0)); sh.paste((0,0,0,140),mask=fm.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(14*S))
        im.paste(sh,(x*S-fm.width//2+10*S,y*S-fm.height//2+16*S),sh); im.paste(fm,(x*S-fm.width//2,y*S-fm.height//2),fm)
    text(im,(900,560),"DE QUE PAÍS\nÉ A BANDEIRA?",62,(255,230,0),(10,20,70),9,rot=-3)
    text(im,(190,640),"🏁",1,(255,255,255)) if False else None
    return out(im,W,H,"m_bandeiras")
# 4 LOGOTIPO
def logo():
    im=base(W,H,grad(W*S,H*S,(245,245,250),(190,200,215)))
    d=ImageDraw.Draw(im); 
    cols=[(255,80,80),(80,160,255),(255,200,40),(60,200,120),(170,100,240),(255,140,50)]
    r=random.Random(5)
    for gx in range(0,W,80):
        for gy in range(0,H,80):
            c=r.choice(cols); d.rectangle([gx*S,gy*S,(gx+80)*S,(gy+80)*S],fill=tuple(int(v*0.55+110) for v in c))
    # hole de logo pixelado
    cx,cy=640,370
    lg=Image.new("RGBA",im.size,(0,0,0,0)); ld=ImageDraw.Draw(lg)
    ld.ellipse([(cx-230)*S,(cy-230)*S,(cx+230)*S,(cy+230)*S],fill=(255,255,255,255)); ld.ellipse([(cx-170)*S,(cy-170)*S,(cx+170)*S,(cy+170)*S],fill=(230,40,60,255)); ld.ellipse([(cx-90)*S,(cy-90)*S,(cx+90)*S,(cy+90)*S],fill=(255,255,255,255))
    small=lg.resize((24,14),Image.NEAREST) if False else lg.resize((W//22,H//22)).resize(lg.size,Image.NEAREST)
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.paste((0,0,0,120),mask=small.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(14*S)); im.paste(sh,(8*S,14*S),sh)
    im.paste(small,(0,0),small)
    text(im,(640,80),"QUE MARCA É ESTA?",80,(255,255,255),(25,25,60),10)
    badge(im,640,655,"LOGOTIPO PIXELADO • ACERTAS?",34,(25,25,60)); return out(im,W,H,"m_logotipo")
# 5 RELOGIO (classico)
def relogio():
    im=base(W,H,radial(W*S,H*S,(40,200,180),(5,60,90),420*S,360*S)); d=ImageDraw.Draw(im)
    cx,cy,R=400,370,260
    d.ellipse([(cx-R-24)*S,(cy-R-24)*S,(cx+R+24)*S,(cy+R+24)*S],fill=(255,200,40))
    d.ellipse([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],fill=(255,255,255))
    for i in range(12):
        a=math.radians(i*30); d.line([(cx+math.sin(a)*(R-20))*S,(cy-math.cos(a)*(R-20))*S,(cx+math.sin(a)*(R-55))*S,(cy-math.cos(a)*(R-55))*S],fill=(30,30,60),width=10*S)
    d.pieslice([(cx-R+10)*S,(cy-R+10)*S,(cx+R-10)*S,(cy+R-10)*S],-90,-90+250,fill=(255,70,90))
    d.ellipse([(cx-170)*S,(cy-170)*S,(cx+170)*S,(cy+170)*S],fill=(255,255,255))
    text(im,(cx,cy),"10",150,(30,30,60),(255,255,255),0,shadow=False)
    text(im,(880,250),"10\nSEGUNDOS",78,(255,255,255),(0,50,80),10,rot=-4)
    text(im,(880,470),"PARA\nRESPONDER!",64,(255,230,60),(80,20,0),9,rot=-4)
    return out(im,W,H,"m_relogio")
# 6 VERSUS
def versus():
    im=base(W,H,grad(W*S,H*S,(0,0,0),(0,0,0))); d=ImageDraw.Draw(im)
    d.polygon([(0,0),(760*S,0),(520*S,H*S),(0,H*S)],fill=(230,40,50)); d.polygon([(760*S,0),(W*S,0),(W*S,H*S),(520*S,H*S)],fill=(30,100,240))
    d.line([(760*S,0),(520*S,H*S)],fill=(255,255,255),width=10*S)
    text(im,(300,250),"CIÊNCIA",96,(255,255,255),(120,0,10),10,rot=4)
    text(im,(980,470),"HISTÓRIA",90,(255,255,255),(0,30,120),10,rot=4)
    def v(dd): dd.ellipse([(640-120)*S,(360-120)*S,(640+120)*S,(360+120)*S],fill=(255,230,0,255))
    glow(im,v,16); text(im,(640,360),"VS",120,(220,30,40),(255,255,255),6,rot=-8,shadow=False)
    badge(im,640,655,"QUEM SABE MAIS?",36,(0,0,0)); return out(im,W,H,"m_versus")
# 7 NUMERO
def numero():
    im=base(W,H,radial(W*S,H*S,(255,230,70),(255,140,0),400*S,360*S)); d=ImageDraw.Draw(im)
    for i in range(0,W,120): d.polygon([(i*S,0),((i+60)*S,0),((i-100)*S,H*S),((i-160)*S,H*S)],fill=(255,255,255,0)) if False else None
    text(im,(380,360),"15",520,(255,255,255),(150,30,0),14,rot=-6)
    text(im,(900,260),"PERGUNTAS",78,(40,10,70),(255,255,255),6,rot=-4,shadow=False)
    text(im,(900,370),"DIFÍCEIS",100,(255,255,255),(150,30,0),10,rot=-4)
    badge(im,900,520,"SÓ UM GÉNIO ACERTA TUDO",32,(40,10,70)); return out(im,W,H,"m_numero")
# 8 DIAGONAL
def diagonal():
    im=base(W,H,grad(W*S,H*S,(15,15,40),(15,15,40))); d=ImageDraw.Draw(im)
    cols=[(255,90,50),(255,170,30),(30,200,170),(60,120,255)]
    for i,c in enumerate(cols): d.polygon([((-200+i*330)*S,H*S),((100+i*330)*S,0),((380+i*330)*S,0),((80+i*330)*S,H*S)],fill=c)
    text(im,(640,230),"VOCÊ\nACERTA\nTUDO?",120,(255,255,255),(15,15,40),12,rot=-5)
    badge(im,640,640,"TESTE SEU CONHECIMENTO",36,(15,15,40)); return out(im,W,H,"m_diagonal")
# 9 ACHE O ERRO
def erro():
    im=base(W,H,grad(W*S,H*S,(255,240,200),(255,200,120))); d=ImageDraw.Draw(im)
    for i,(x0,col) in enumerate([(70,(120,200,255)),(670,(120,200,255))]):
        d.rounded_rectangle([x0*S,150*S,(x0+540)*S,560*S],radius=30*S,fill=col,outline=(40,40,60),width=8*S)
        d.ellipse([(x0+190)*S,(230)*S,(x0+350)*S,(390)*S],fill=(255,210,60)); d.rectangle([(x0+170)*S,390*S,(x0+370)*S,540*S],fill=(230,80,80))
        d.ellipse([(x0+225)*S,290*S,(x0+245)*S,310*S],fill=(30,30,30)); d.ellipse([(x0+295+(0 if i==0 else 18))*S,290*S,(x0+315+(0 if i==0 else 18))*S,310*S],fill=(30,30,30))
        d.arc([(x0+225)*S,300*S,(x0+315)*S,370*S],20,160,fill=(30,30,30),width=6*S)
    d.ellipse([940*S,200*S,1090*S,340*S],outline=(230,20,40),width=12*S)
    text(im,(640,80),"ACHE O ERRO!",90,(230,30,50),(255,255,255),10,rot=-2)
    text(im,(640,640),"TEMPO: 10 SEGUNDOS",52,(40,40,60),(255,255,255),7)
    return out(im,W,H,"m_erro")
# 10 ESPACO (pergunta + planeta)
def espaco(w=W,h=H,name="m_espaco",lay="h"):
    im=base(w,h,radial(w*S,h*S,(70,40,170),(5,5,25),w*S//2,h*S//2)); stars(im,140 if lay=="h" else 220,9)
    if lay=="h":
        planet(im,330,380,210,(255,200,120),(160,70,40)); text(im,(900,230),"QUAL\nPLANETA\nÉ ESTE?",92,(255,255,255),(40,10,110),11,rot=-4)
        badge(im,900,520,"ESPAÇO • 15 PERGUNTAS",34,(255,90,150))
    return out(im,w,h,name)
for f in (sombra,zoom,bandeiras,logo,relogio,versus,numero,diagonal,erro,espaco): f()
print("ok")

import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from mk import *
from PIL import Image, ImageEnhance
def load(i): return Image.open(f"f{i}.jpg").convert("RGB")
def hcrop(im,cy,zoom=1.0):
    w=int(1080/zoom); h=int(w*9/16); y=max(0,min(1920-h,int(cy-h/2))); x=(1080-w)//2
    return im.crop((x,y,x+w,y+h)).resize((W*S,H*S),Image.LANCZOS)
def vig(im,amt=140):
    m=radial(im.width//4,im.height//4,(0,0,0),(255,255,255)).resize(im.size,Image.BICUBIC).convert("L")
    dark=Image.new("RGB",im.size,(0,0,0)); return Image.composite(im,dark,m.point(lambda v:min(255,v+amt)))
def band(im,y0,y1,col=(0,0,0),a=150):
    L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    for y in range(y0*S,y1*S):
        t=(y-y0*S)/((y1-y0)*S); d.line([(0,y),(im.width,y)],fill=col+(int(a*(1-t)),))
    im.paste(L,(0,0),L)
# 1 sombra
im=hcrop(load(1),1010,1.0); im=ImageEnhance.Contrast(im).enhance(1.1)
text(im,(900,230),"QUEM É\nESSE\nANIMAL?",92,(255,255,255),(0,0,0),11,rot=-3)
badge(im,900,520,"ADIVINHA PELA SOMBRA",34,(255,90,0)); out(im,W,H,"r_sombra")
# 2 zoom flamingo
im=hcrop(load(2),760,1.0)
cx,cy,R=640,370,300
mask=Image.new("L",im.size,0); ImageDraw.Draw(mask).ellipse([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],fill=255)
dark=ImageEnhance.Brightness(im).enhance(0.35).filter(ImageFilter.GaussianBlur(10*S))
big=hcrop(load(2),700,1.6)
im2=Image.composite(big,dark,mask); d=ImageDraw.Draw(im2)
d.ellipse([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],outline=(255,255,255),width=14*S)
d.line([(cx+R*0.71)*S,(cy+R*0.71)*S,(cx+R*1.3)*S,(cy+R*1.3)*S],fill=(255,255,255),width=34*S)
text(im2,(200,120),"ZOOM!",120,(255,230,60),(120,0,40),10,rot=8)
text(im2,(1080,560),"QUE\nANIMAL\nÉ?",76,(255,255,255),(120,0,40),9,rot=-5)
out(im2,W,H,"r_zoom")
# 3 espaco
im=hcrop(load(4),905,1.0)
# empurra texto à direita: espelhar? planeta já à direita-> espelha para ficar à esquerda
im=im.transpose(Image.FLIP_LEFT_RIGHT); band(im,0,1)
text(im,(900,230),"QUAL\nPLANETA\nÉ ESTE?",92,(255,255,255),(10,20,90),11,rot=-3)
badge(im,900,520,"ESPAÇO • 15 PERGUNTAS",34,(255,90,150)); out(im,W,H,"r_espaco")
# 4 coruja
im=hcrop(load(5),850,1.0); im=im.filter(ImageFilter.GaussianBlur(0)); band(im,0,260,(0,0,0),170)
text(im,(640,85),"VOCÊ CONHECE ESTA AVE?",70,(255,235,60),(0,0,0),10)
badge(im,640,665,"TESTE SEU CONHECIMENTO",36,(20,120,60)); out(im,W,H,"r_coruja")
# versoes por rede (Saturno) - vertical
def v(name,lay):
    w,h=1080,1920; base_=load(4)
    if lay=="pagina":
        im=base_.resize((w*S,h*S),Image.LANCZOS); band(im,1100,1920,(0,0,0),0)
        L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
        for y in range(1100*S,h*S): d.line([(0,y),(w*S,y)],fill=(0,0,0,int(210*(y-1100*S)/(820*S))))
        im.paste(L,(0,0),L)
        text(im,(540,1480),"QUAL\nPLANETA\nÉ ESTE?",150,(255,255,255),(10,20,90),14,rot=-3)
        badge(im,540,1760,"ESPAÇO • 10 PERGUNTAS",50,(255,90,150))
    elif lay=="instagram":
        im=grad(w*S,h*S,(255,90,150),(90,20,160))
        ph=base_.crop((0,300,1080,1500)).resize((960*S,1067*S),Image.LANCZOS)
        m=Image.new("L",ph.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,ph.width-1,ph.height-1],radius=60*S,fill=255)
        im.paste(ph,(60*S,420*S),m)
        text(im,(540,230),"SABES QUAL É?",120,(255,245,90),(90,0,110),14,rot=3)
        badge(im,540,1700,"ESPAÇO • 6 PERGUNTAS",52,(30,10,80))
    else:
        z=base_.crop((140,250,940,1450)).resize((w*S,int(w*S*1200/800)),Image.LANCZOS).crop((0,0,w*S,h*S))
        im=z; L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
        for y in range(0,h*S): 
            a=int(190*max(0,(y-1150*S)/(770*S)) + 150*max(0,1-y/(380*S)))
            d.line([(0,y),(w*S,y)],fill=(0,0,0,min(230,a)))
        im.paste(L,(0,0),L)
        text(im,(540,250),"10 PERGUNTAS",120,(0,255,220),(0,30,40),10)
        text(im,(540,1560),"ACERTAS\nTODAS?",170,(255,255,255),(255,0,120),14,rot=-3)
    out(im,w,h,"rv_"+lay)
for l in ("pagina","instagram","tiktok"): v(l,l)
# folhas
ns=["r_sombra","r_zoom","r_espaco","r_coruja"]
sh=Image.new("RGB",(1280,720)); 
for i,n in enumerate(ns): sh.paste(Image.open(n+".png").resize((640,360)),((i%2)*640,(i//2)*360))
sh.save("folha_real_modelos.png")
a=[Image.open(f"rv_{x}.png").resize((540,960)) for x in("pagina","instagram","tiktok")]
y=Image.open("r_espaco.png").resize((640,360))
sh=Image.new("RGB",(1620,960+380),(20,20,30))
for i,im in enumerate(a): sh.paste(im,(i*540,0))
sh.paste(y,(490,980)); sh.save("folha_real_redes.png")

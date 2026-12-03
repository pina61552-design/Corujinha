import cv2, numpy as np
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'imagens')
paths={'ref':D+'/corujinha_bico_fechado.jpg','blink':D+'/corujinha_olhos_fechados.jpg','half':D+'/corujinha_meio_aberto.jpg','wide':D+'/corujinha_bem_aberto.jpg'}
im={k:cv2.imread(v) for k,v in paths.items()}
ref=im['ref']; H,W=ref.shape[:2]
def prep(a):
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    g=cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(g,(0,0),1.2)
rg=prep(ref)
# regiao de ajuste: parte superior (cabeca, oculos), sem bico/olhos interiores
m=np.zeros(rg.shape,np.uint8); m[330//1:700//1+0, :]=0
m[:]=0; m[300:640,20:560]=255   # cabeca em meia-resolucao
out={'ref':ref}
for k in ['blink','half','wide']:
    w=np.eye(2,3,dtype=np.float32)
    try:
        cc,w=cv2.findTransformECC(rg,prep(im[k]),w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),m,5)
    except cv2.error as e:
        print(k,'ECC falhou',e); continue
    w2=w.copy(); w2[:,2]*=2   # para resolucao total
    out[k]=cv2.warpAffine(im[k],w2,(W,H),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    print(k,'cc=%.4f'%cc,'tx,ty=',w2[0,2].round(1),w2[1,2].round(1),'A=',w2[:,:2].round(4).tolist())
    cv2.imwrite(f'al_{k}.png',out[k])
    d=cv2.absdiff(out[k],ref); cv2.imwrite(f'diff_{k}.png',np.clip(d*3,0,255).astype(np.uint8))
cv2.imwrite('al_ref.png',ref)
# alfa por croma-key: roxo = fundo
hsv=cv2.cvtColor(ref,cv2.COLOR_BGR2HSV)
h=hsv[...,0].astype(int)  # 0-179
bgm=((h>115)&(h<160)&(hsv[...,1]>35)).astype(np.uint8)
fg=1-bgm
# preencher buracos: flood fill do fundo a partir dos cantos
ff=fg.copy()*255; 
inv=255-ff; msk=np.zeros((H+2,W+2),np.uint8)
cv2.floodFill(inv,msk,(5,5),128)
fgfill=(inv!=128).astype(np.uint8)
fgfill=cv2.morphologyEx(fgfill,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
fgfill=cv2.erode(fgfill,np.ones((3,3),np.uint8))
a=cv2.GaussianBlur(fgfill.astype(np.float32),(0,0),1.6)
cv2.imwrite('alpha.png',(a*255).astype(np.uint8))
print('alpha medio',a.mean().round(3))

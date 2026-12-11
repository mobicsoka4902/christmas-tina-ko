import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
import cv2
from scipy import ndimage
S='/tmp/ctimg/ui_sharedassets4/'; OUT='new/sa4/'
def lerp_fill(a,x0,x1,y0=0,y1=None,k=3):
    a=a.astype(float).copy(); H=a.shape[0]; y1=H if y1 is None else y1
    l=a[y0:y1,x0-k:x0].mean(1,keepdims=True); r=a[y0:y1,x1:x1+k].mean(1,keepdims=True)
    t=np.linspace(0,1,x1-x0)[None,:,None]
    a[y0:y1,x0:x1]=l*(1-t)+r*t
    return a
def erase(a,rect,thr=40,k=9,dil=1,light=False):
    x0,y0,x1,y1=rect; pad=k
    X0,Y0,X1,Y1=max(0,x0-pad),max(0,y0-pad),min(a.shape[1],x1+pad),min(a.shape[0],y1+pad)
    sub=a[Y0:Y1,X0:X1,:3].astype(np.uint8).copy()
    lum=cv2.cvtColor(sub,cv2.COLOR_RGB2GRAY)
    if light: diff=lum.astype(int)-cv2.morphologyEx(lum,cv2.MORPH_OPEN,np.ones((k,k),np.uint8))
    else: diff=cv2.morphologyEx(lum,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8)).astype(int)-lum
    m=np.zeros(lum.shape,bool); m[y0-Y0:y1-Y0,x0-X0:x1-X0]=True
    m&=diff>thr
    if dil: m=ndimage.binary_dilation(m,iterations=dil)
    res=cv2.inpaint(sub,(m*255).astype(np.uint8),3,cv2.INPAINT_TELEA)
    a[Y0:Y1,X0:X1,:3]=res
def draw(a,s,fname,fs,col,x=None,cy=None,align='left',x1=None,tracking=0,alpha=1.0,clip=None):
    H,W=a.shape[:2]
    m=text_mask((W,H),[s],fname,fs,align=align,x0=x if align!='right' else 0,x1=x1 if x1 is not None else W,cy=cy,tracking=tracking)
    mm=np.asarray(m).astype(float)/255*alpha
    if clip is not None:
        c=np.zeros((H,W)); c[clip[1]:clip[3],clip[0]:clip[2]]=1; mm*=c
    for c in range(3): a[...,c]=a[...,c]*(1-mm)+col[c]*mm
    return mask_bbox(m)
def leader(a,old_x1,new_x1,cy,gap=9):
    """extend dotted leader line leftwards from old start to new text end"""
    lum=a[...,:3].sum(2)
    band=slice(int(cy)-5,int(cy)+6)
    # find leader: first dark-ish dot right of old_x1
    bg=np.median(lum[band,old_x1+2:old_x1+200],axis=1,keepdims=True)
    d=(bg-lum[band,:])>25
    cols=np.nonzero(d[:,old_x1+3:old_x1+60].any(0))[0]
    if len(cols)==0: print('  no leader'); return
    xs=old_x1+3+cols[0]
    row=d[:,xs:xs+120].any(0).astype(float)
    ac=[(row[:-p]*row[p:]).sum() for p in range(1,12)]; p=int(np.argmax(ac[1:]))+2
    target=new_x1+gap
    for x in range(xs-1,target-1,-1):
        a[band,x,:3]=a[band,x+p,:3]
    print('  leader start',xs,'period',p,'->',target)
def vtab(a,x0,x1,y0,y1,big,small,col,alpha=1.0):
    H,W=a.shape[:2]; cx=(x0+x1)/2
    y=y0
    for txt,fs in ((big,19),(small,13)):
        for ch in txt:
            tile=text_mask((W,H),[ch],'serifB',fs,x0=int(cx-30),x1=int(cx+30),cy=y+fs*0.56)
            mm=np.asarray(tile).astype(float)/255*alpha
            for c in range(3): a[...,c]=a[...,c]*(1-mm)+col[c]*mm
            y+=fs*1.08
        y+=5
pairs=[]
def fin(n,o,a):
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGBA'); im.save(OUT+n+'.png'); pairs.append((n,o,im)); return im
G=(43,43,43)
# ---------------- Basic
n='Config_BasicConfigBG_EN'; o=Image.open(S+n+'.png').convert('RGBA'); a=np.asarray(o).astype(float)
for rect,s in [((87,64,191,79),'화면 모드'),((87,155,181,173),'퀵 메뉴'),((87,245,171,264),'스킵 방식'),((86,333,463,352),'음성 재생 중 음악 음량 낮추기')]:
    cy={64:71.5,155:162.5,245:252.5,333:340.5}[rect[1]]
    erase(a,(rect[0]-2,rect[1]-3,rect[2]+3,rect[3]+3))
    bb=draw(a,s,'sans',15.5,G,x=87,cy=cy-1)
    print(s,bb); leader(a,rect[2],bb[2],cy-1+0)
for rect,s in [((604,71,735,89),'UI 투명도'),((602,156,691,175),'글자 속도'),((602,234,689,249),'자동 넘김 속도')]:
    erase(a,(rect[0]-2,rect[1]-3,rect[2]+3,rect[3]+3))
    print(s,draw(a,s,'sans',15.5,G,x=603,cy=rect[1]+7.5-1))
for rect,s,al in [((644,186,693,199),'느림','left'),((856,186,900,199),'빠름','right'),((644,264,693,277),'느림','left'),((856,264,900,277),'빠름','right')]:
    erase(a,(rect[0]-2,rect[1]-2,rect[2]+2,rect[3]+2))
    print(s,draw(a,s,'serifB',13.5,(60,60,60),x=644,x1=900,align=al,cy=(rect[1]+rect[3])/2-1))
b=lerp_fill(a,5,35,22,108,k=2); a[...]=b
vtab(a,5,35,30,102,'기본','설정',(84,81,74))
fin(n,o,a)
# ---------------- Sound
n='Config_SoundConfigBG_EN'; o=Image.open(S+n+'.png').convert('RGBA'); a=np.asarray(o).astype(float)
for rect,s in [((109,84,218,99),'전체 음량'),((110,130,213,145),'음악 음량'),((109,177,227,192),'효과음 음량'),((109,225,227,244),'시스템음 음량'),((108,272,210,287),'음성 음량')]:
    erase(a,(rect[0]-3,rect[1]-3,rect[2]+3,rect[3]+3))
    print(s,draw(a,s,'sans',15.5,G,x=109,cy=rect[1]+7.5-1))
rect=(85,325,251,344); erase(a,(rect[0]-2,rect[1]-3,rect[2]+3,rect[3]+3)); bb=draw(a,'대사 넘길 때 음성','sans',15.5,G,x=86,cy=332.5-1); print(bb); leader(a,rect[2],bb[2],332)
lum0=a[...,:3].sum(2)/3
for cy,s in [(91,'징샤오란'),(160,'사쿠라이 칸나'),(225.5,'사쿠라이 에미'),(288,'사쿠라 시오리'),(352,'장샤오모'),(418,'그 외')]:
    cyi=int(cy)
    # panel bottom
    yb=cyi
    ref=lum0[cyi-8,716]
    while yb<a.shape[0]-1 and lum0[yb,716]>ref-7: yb+=1
    erase(a,(596,cyi-11,712,min(yb,cyi+17)),thr=45,dil=2)            # bold name
    erase(a,(714,cyi-22,900,yb),thr=3,k=13,dil=2)                     # faded big decor
    draw(a,s,'serif',36,(214,214,211),x=730,cy=cy+9,alpha=0.85,clip=(714,cyi-30,900,yb))
    print(s,'panel bottom',yb,draw(a,s,'serifB',15.5,G,x=600,cy=cy-1))
b=lerp_fill(a,4,34,144,238,k=2); a[...]=b
vtab(a,4,34,152,233,'소리','설정',(84,81,74))
fin(n,o,a)
# ---------------- PageOff tabs
for n,big in [('Config_BasicPageOff_EN','기본'),('Config_SoundPageOff_EN','소리')]:
    o=Image.open(S+n+'.png').convert('RGBA'); a=np.asarray(o).astype(float)
    al=a[...,3]; txt=al>208
    ys,xs=np.nonzero(txt); print(n,o.size,'text bbox',xs.min(),ys.min(),xs.max(),ys.max())
    a[txt]=(199,199,195,204)
    H,W=a.shape[:2]; cx=(xs.min()+xs.max()+1)/2; y=ys.min()+3
    for t_,fs in ((big,19),('설정',13)):
        for ch in t_:
            tile=np.asarray(text_mask((W,H),[ch],'serifB',fs,x0=int(cx-30),x1=int(cx+30),cy=y+fs*0.56)).astype(float)/255
            for c in range(3): a[...,c]=a[...,c]*(1-tile)+220*tile
            a[...,3]=a[...,3]*(1-tile)+255*tile
            y+=fs*1.08
        y+=5
    fin(n,o,a)
# ---------------- Mute toggle
n='Config_ToggleQuietBG_EN'; o=Image.open(S+n+'.png').convert('RGBA'); a=np.asarray(o).astype(float)
a[:,21:]=0
m=np.asarray(text_mask(o.size,['음소거'],'serifB',12.5,align='left',x0=24,cy=o.height/2-0.8)).astype(float)
a[...,:3][m>0]=(61,61,61); a[...,3]=np.maximum(a[...,3],m); print(n,mask_bbox(Image.fromarray(m.astype('uint8'))))
fin(n,o,a)
sheet([p for p in pairs if 'BG_EN' in p[0] and 'Toggle' not in p[0]],'p_cfg.png',cellw=977,cols=1)
sheet([p for p in pairs if 'Page' in p[0] or 'Toggle' in p[0]],'p_cfg2.png',cellw=80,cols=3)

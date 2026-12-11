import sys, json, shutil; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
N4='/mnt/project-files/christmas-tina/img/new/sa4/'
OUT='new/'; pairs=[]
def L(n): return Image.open('x/'+n+'.png').convert('RGBA')
def glow_layer(mask,col,radius,strength):
    g=mask.filter(ImageFilter.GaussianBlur(radius))
    ga=np.clip(np.asarray(g).astype(float)*strength,0,255).astype('uint8')
    im=Image.new('RGBA',mask.size,tuple(col)+(0,)); im.putalpha(Image.fromarray(ga)); return im
def save(n,o,im):
    assert im.size==o.size; im.save(OUT+n+'.png'); pairs.append((n,o,im))
# exact duplicates of sa4 textures -> reuse
for k,v in json.load(open('match.json')).items():
    o=L(k); im=Image.open(N4+v[0]+'.png').convert('RGBA'); save(k,o,im)
# title normal
T={'start':'시작','chapter':'챕터','load':'불러오기','system':'설정','extra':'특전','exit':'종료'}
for k,s in T.items():
    n='title_%sbtn_PC_EN_1227'%k; o=L(n)
    m=text_mask(o.size,[s],'serifB',17 if k=='load' else 21,align='left',x0=14,cy=15,tracking=0 if k=='load' else 1.5)  # load: button rect only as wide as 'LOAD' (x<=81)
    im=over(over(Image.new('RGBA',o.size,(56,90,138,0)),glow_layer(m,(56,90,138),2.0,2.0)),colorize(m,(244,246,248)))
    save(n,o,im)
# chapter buttons (dark text, white glow)
for n,s,fs in [('Chapter_BtnBack_EN','뒤로',19),('Chapter_BtnLoadChapter_EN','챕터 불러오기',20)]:
    o=L(n); m=text_mask(o.size,[s],'serifSB',fs,cy=o.height/2-1,tracking=1.0)
    im=over(over(Image.new('RGBA',o.size,(255,255,255,0)),glow_layer(m,(255,255,255),3.0,2.0)),colorize(m,(70,74,94)))
    save(n,o,im)
# icon + label below
for n,s in [('SaveLoad_Back_Off','뒤로'),('Config_BtnBack_Normal','뒤로'),('Config_BtnReset_Normal','초기화'),('backLogBack','뒤로')]:
    o=L(n); a=np.asarray(o).astype(float); H,W=a.shape[:2]
    rows=a[...,3].max(1); lo=int(H*0.55); hi=int(H*0.82)
    yg=lo+int(np.argmin(rows[lo:hi]))
    lab=a[yg:]; ys=np.nonzero(lab[...,3].max(1)>200)[0]; xs=np.nonzero(lab[...,3].max(0)>200)[0]
    cy=yg+(ys.min()+ys.max()+1)/2; cx=(xs.min()+xs.max()+1)/2
    core=lab[lab[...,3]>230][:,:3]; lum=core.sum(1); tc=tuple(int(v) for v in core[lum.argsort()[len(lum)//2]])
    b=a.copy(); b[yg:]=0; base=Image.fromarray(b.astype('uint8'),'RGBA')
    small=(n=='backLogBack')
    m=text_mask(o.size,[s],'sansB' if small else 'serifSB',11 if small else 17,x0=int(cx-W),x1=int(cx+W),cy=cy-1,tracking=0.3)
    lay=np.asarray(m).copy(); lay[:yg-1]=0; m=Image.fromarray(lay)
    if small: im=over(over(base,glow_layer(m,(72,164,234),1.5,1.6)),colorize(m,(255,255,255)))
    else: im=over(over(base,glow_layer(m,(60,110,140),1.5,0.8)),colorize(m,tc))
    print(n,'yg',yg,'cy',cy,'cx',cx,tc); save(n,o,im)
# small pill back: same look as Extra_Back_Off? different shade -> own fill
n='btn_back_normal_pc'; o=L(n); a=np.asarray(o).astype(float); H,W=a.shape[:2]
r=H//2+2; l=a[2:H-2,r-3:r].mean(1,keepdims=True); rr=a[2:H-2,W-r:W-r+3].mean(1,keepdims=True)
t=np.linspace(0,1,W-2*r)[None,:,None]; b=a.copy(); b[2:H-2,r:W-r]=l*(1-t)+rr*t
base=Image.fromarray(b.astype('uint8'),'RGBA')
# sample original text colour
txt=a[6:H-6,70:120]; bgc=b[6:H-6,70:120]; d=np.abs(txt-bgc).sum(2); tc=tuple(int(v) for v in txt[d>d.max()*0.8][:,:3].mean(0))
m=text_mask(o.size,['뒤로'],'serifSB',14,cy=H/2-0.8,tracking=0.4)
print(n,'text col',tc); save(n,o,over(base,colorize(m,tc)))
# NO DATA
n='SaveLoad_Img[NoData]'; o=L(n)
m=text_mask(o.size,['기록 없음'],'sansB',13,cy=o.height/2-1,tracking=0.5)
save(n,o,colorize(m,(188,185,177)))
print(len(pairs))
sheet(pairs,'p_sa1.png',cellw=320,cols=2)

import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
S='/tmp/ctimg/ui_sharedassets4/'
OUT='new/sa4/'
pairs=[]
def L(n): return Image.open(S+n+'.png').convert('RGBA')
def lerp_fill(a,x0,x1,y0=0,y1=None,k=3):
    a=a.astype(float); H=a.shape[0]; y1=H if y1 is None else y1
    l=a[y0:y1,x0-k:x0].mean(1,keepdims=True); r=a[y0:y1,x1:x1+k].mean(1,keepdims=True)
    t=np.linspace(0,1,x1-x0)[None,:,None]
    a[y0:y1,x0:x1]=l*(1-t)+r*t
    return a
def core_bbox(a,pred):
    ys,xs=np.nonzero(pred(a)); return int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1
def glow_layer(mask,col,radius,strength):
    g=mask.filter(ImageFilter.GaussianBlur(radius))
    ga=np.clip(np.asarray(g).astype(float)*strength,0,255).astype('uint8')
    im=Image.new('RGBA',mask.size,tuple(col)+(0,)); im.putalpha(Image.fromarray(ga)); return im
def save(n,o,a_or_im):
    im=a_or_im if isinstance(a_or_im,Image.Image) else Image.fromarray(np.clip(a_or_im,0,255).astype('uint8'),'RGBA')
    assert im.size==o.size
    im.save(OUT+n+'.png'); pairs.append((n,o,im)); return im
# ---------- Menu buttons
MENU={'Save':('저장','기억에 새기기'),'Load':('불러오기','기억 떠올리기'),'System':('설정','짐 정리'),'Title':('타이틀','다른 여행'),'Exit':('종료','여행 마치기'),'Back':('뒤로','돌아가기')}
for k,(n_,h_) in MENU.items():
    for suf,s in (('Normal',n_),('Hight',h_)):
        n='Menu_%s_%s'%(k,suf); o=L(n); a=np.asarray(o).astype(float); H,W=a.shape[:2]
        b=lerp_fill(a,22,W-22,3,H-3)
        base=Image.fromarray(b.astype('uint8'),'RGBA')
        m=text_mask(o.size,[s],'serifSB',19,cy=H/2-1.2,tracking=1.0)
        if suf=='Normal':
            im=over(base,colorize(m,(115,168,193)))
        else:
            im=over(over(base,glow_layer(m,(200,240,255),2.2,1.5)),colorize(m,(255,255,255)))
        # keep original alpha outside? fine
        save(n,o,im)
# ---------- Title menu (text + glow on transparent)
TITLE={'Start':'여행 시작','Loading':'기억 떠올리기','System':'짐 정리','Extra':'특전','Exit':'여행 마치기','Chapter':'챕터 선택'}
for k,s in TITLE.items():
    n='Title_%s_EN'%k; o=L(n); a=np.asarray(o).astype(int)
    bb=core_bbox(a,lambda a:(a[...,3]>220)&(a[...,:3].min(2)>235))
    m=text_mask(o.size,[s],'serifSB',21,align='left',x0=bb[0],cy=(bb[1]+bb[3])/2-1 if k not in('Start','Loading','System','Exit') else o.height/2-1,tracking=1.0)
    gl=glow_layer(m,(124,211,253),3.0,2.2)
    im=over(over(Image.new('RGBA',o.size,(124,211,253,0)),gl),colorize(m,(255,255,255)))
    print(n,'core',bb,'new',mask_bbox(m)); save(n,o,im)
# ---------- Chapter load/return
for n,s in [('Chapter_Load_Hight','챕터 불러오기'),('Chapter_Load_Normal','챕터 불러오기'),('Chapter_Return_Hight','돌아가기'),('Chapter_Return_Normal','돌아가기')]:
    o=L(n); a=np.asarray(o).astype(int)
    if 'Hight' in n:
        bb=core_bbox(a,lambda a:(a[...,3]>220)&(a[...,:3].min(2)>235))
        m=text_mask(o.size,[s],'serifSB',23 if 'Load' in n else 19,cy=o.height/2-1,tracking=1.0)
        im=over(over(Image.new('RGBA',o.size,(155,227,254,0)),glow_layer(m,(155,227,254),3.2,2.4)),colorize(m,(255,255,255)))
    else:
        bb=core_bbox(a,lambda a:(a[...,3]>220)&(a[...,:3].max(2)<120))
        m=text_mask(o.size,[s],'serifSB',23 if 'Load' in n else 19,cy=o.height/2-1,tracking=1.0)
        im=over(over(Image.new('RGBA',o.size,(255,255,255,0)),glow_layer(m,(255,255,255),3.0,2.0)),colorize(m,(70,74,94)))
    print(n,o.size,'core',bb,'new',mask_bbox(m)); save(n,o,im)
# ---------- Extra pills
EXTRA={'Gallery':('갤러리','그림 감상'),'Movie':('무비','영상 감상'),'Music':('음악','음악 감상'),'Sidestory':('사이드 스토리','덤 이야기'),'Back':('뒤로','타이틀로 돌아가기')}
for k,(off,on) in EXTRA.items():
    for suf,s in (('Off',off),('On',on),('Off__2',off),('On__2',on)):
        n='Extra_%s_%s'%(k,suf); o=L(n); a=np.asarray(o).astype(float); H,W=a.shape[:2]
        if (W,H)==(117,31):   # plain text "Back to Title"
            s2='타이틀로'
            m=text_mask(o.size,[s2],'serifSB',19,cy=H/2-1,tracking=0.5)
            if 'On' in suf: im=over(over(Image.new('RGBA',o.size,(255,255,255,0)),glow_layer(m,(255,255,255),2.2,1.6)),colorize(m,(255,255,255)))
            else: im=over(over(Image.new('RGBA',o.size,(112,140,157,0)),glow_layer(m,(112,140,157),1.6,1.2)),colorize(m,(255,255,255)))
            save(n,o,im); continue
        big=H>30
        r=H//2+2
        b=lerp_fill(a,r,W-r,2 if not big else 3,H-(2 if not big else 3))
        base=Image.fromarray(b.astype('uint8'),'RGBA')
        fs=21 if big else 14
        m=text_mask(o.size,[s],'serifM' if big else 'serifSB',fs,cy=H/2-(1.2 if big else 0.8),tracking=0.8 if big else 0.4)
        if 'Off' in suf: im=over(base,colorize(m,(90,105,108),0.75))
        else:
            if big: im=over(base,colorize(m,(120,188,206)))
            else: im=over(over(base,glow_layer(m,(110,150,160),1.2,1.6)),colorize(m,(255,255,255)))
        save(n,o,im)
# ---------- Config pills
CFG={'All':'전부','Already':'읽은 글만','DoNot':'끊지 않음','Interrupt':'끊음','Dont':'그대로','Lower':'낮춤','FullScreen':'전체 화면','Window':'창 모드','Lock':'고정','Unlock':'고정 해제'}
for k,s in CFG.items():
    for suf in ('Off','On'):
        n='Config_%s_%s'%(k,suf); o=L(n); a=np.asarray(o).astype(float); H,W=a.shape[:2]
        ic=np.array([187,187,187,255.]) if suf=='Off' else np.array([255,255,255,255.])
        b=a.copy(); reg=np.zeros((H,W),bool); reg[8:H-8,11:W-11]=True
        dif=(np.abs(a-ic).sum(2)>12)&reg
        from scipy import ndimage as _nd
        dif=_nd.binary_dilation(dif,iterations=1)&reg
        b[dif]=ic
        base=Image.fromarray(b.astype('uint8'),'RGBA')
        m=text_mask(o.size,[s],'serifB',15,cy=H/2-0.6,tracking=0.3)
        if suf=='Off':
            sh=ImageChops.offset(m,1,1)
            im=over(over(base,colorize(sh,(150,150,150),0.8)),colorize(m,(255,255,255)))
        else: im=over(base,colorize(m,(50,50,50)))
        save(n,o,im)
# ---------- MsgBox yes/no
for n,s in [('MsgBox_Yes_On','예'),('MsgBox_Yes_Off','예'),('MsgBox_No_On','아니요'),('MsgBox_No_Off','아니요')]:
    o=L(n); a=np.asarray(o).astype(float); H,W=a.shape[:2]
    # find gap column between icon and text
    al=a[...,3]; cols=al.max(0)
    ic_end=[x for x in range(30,W) if cols[x]<12]
    x_gap=ic_end[0] if ic_end else 56
    txt=a[:,x_gap:]; ys=np.nonzero(txt[...,3].max(1)>200)[0]; xs=np.nonzero(txt[...,3].max(0)>200)[0]
    cy=(ys.min()+ys.max()+1)/2; x_text=x_gap+xs.min()
    b=a.copy(); b[:,x_gap:]=0
    base=Image.fromarray(b.astype('uint8'),'RGBA')
    fs=25 if s=='예' else 17
    m=text_mask(o.size,[s],'sansM',fs,align='left',x0=x_text-1 if s=='예' else x_text-6,cy=cy-1.5)
    if 'On' in n: im=over(over(base,glow_layer(m,(41,212,255),2.5,1.8)),colorize(m,(255,255,255)))
    else: im=over(base,colorize(m,(255,255,255),0.92))
    print(n,o.size,'gap',x_gap,'cy',cy,'xt',x_text,mask_bbox(m)); save(n,o,im)
# ---------- icon buttons with label below
for n,s in [('SaveLoad_Back_On','뒤로'),('SaveLoad_Back_Off','뒤로'),('Config_Back_Hight','뒤로'),('Config_Back_Normal','뒤로'),('Config_Reset_Hight','초기화'),('Config_Reset_Normal','초기화')]:
    o=L(n); a=np.asarray(o).astype(float); H,W=a.shape[:2]
    al=a[...,3]; rows=al.max(1)
    # label rows: below the icon; find the lowest-min row between y=60..80
    yg=60+int(np.argmin(rows[60:82]))
    lab=a[yg:]; ys=np.nonzero(lab[...,3].max(1)>200)[0]; xs=np.nonzero(lab[...,3].max(0)>200)[0]
    cy=yg+(ys.min()+ys.max()+1)/2; cx=(xs.min()+xs.max()+1)/2
    core=lab[lab[...,3]>230][:,:3]; lum=core.sum(1); tc=tuple(int(v) for v in core[lum.argsort()[len(lum)//2]])
    b=a.copy(); b[yg:]=0; base=Image.fromarray(b.astype('uint8'),'RGBA')
    m=text_mask(o.size,[s],'serifSB',17,x0=int(cx-W),x1=int(cx+W),cy=cy-1,tracking=0.3)
    lay=np.asarray(m).copy(); lay[:yg-1]=0; m=Image.fromarray(lay)
    on=('On' in n) or ('Hight' in n)
    if on: im=over(over(base,glow_layer(m,(120,215,255),2.4,1.9)),colorize(m,(255,255,255)))
    else: im=over(over(base,glow_layer(m,(60,110,140),1.5,0.8)),colorize(m,tc))
    print(n,o.size,'yg',yg,'cy',cy,'cx',cx,tc); save(n,o,im)
if __name__=='__main__':
    def grp(pref): return [p for p in pairs if p[0].startswith(pref)]
    sheet(grp('Menu')+grp('Title')+grp('Chapter_'),'p_ui1.png',cellw=320,cols=2)
    sheet(grp('Extra'),'p_ui2.png',cellw=320,cols=2)
    sheet(grp('Config')+grp('MsgBox')+grp('SaveLoad'),'p_ui3.png',cellw=200,cols=3)

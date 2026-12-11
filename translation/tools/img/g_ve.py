import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
SRC='/tmp/ctimg/png/sprite/'
def outlined(size,s,fs,x=None,fname='sans',cy=None,col=(255,255,255),ocol=(0,0,0)):
    W,H=size
    f=font(fname,fs*4); w=f.getlength(s)/4
    x0=(W-w)/2 if x is None else x
    m=text_mask(size,[s],fname,fs,align='left',x0=x0,cy=cy)
    o=text_mask(size,[s],fname,fs,align='left',x0=x0,cy=cy,stroke=1.0)
    im=over(colorize(o,ocol),colorize(m,col))
    return im,x0,f
def seg_x(s,sub,f,x0):
    i=s.index(sub); a=x0+f.getlength(s[:i])/4; b=a+f.getlength(sub)/4
    return int(a)-1,int(b)+2
def blur_seg(im,a,b,k=9,alpha=0.85,gray=215):
    a=max(0,a); b=min(im.width,b)
    arr=np.asarray(im).astype(float)
    pre=arr.copy(); pre[...,:3]*=pre[...,3:]/255
    seg=np.zeros_like(pre); seg[:,a:b]=pre[:,a:b]
    ker=np.ones(k)/k
    out=np.apply_along_axis(lambda r:np.convolve(r,ker,mode='same'),1,seg.reshape(seg.shape[0],seg.shape[1]*1,4).transpose(2,0,1).reshape(4*seg.shape[0],seg.shape[1])).reshape(4,seg.shape[0],seg.shape[1]).transpose(1,2,0)
    # streak look: keep some rows sharper
    al=out[...,3:]
    rgb=np.where(al>0,out[...,:3]/np.maximum(al,1e-6)*255,0)
    rgb=rgb*0.0+ (gray*(rgb/255.0)+ (1-rgb/255.0)*40)
    res=arr.copy()
    lo=max(0,a-k//2); hi=min(im.width,b+k//2)
    res[:,a:b]=0
    blurred=np.concatenate([rgb,al*alpha],2)
    # composite blurred over cleared
    reg=res[:,lo:hi]; bl=blurred[:,lo:hi]
    ba=bl[...,3:]/255; ra=reg[...,3:]/255
    oa=ba+ra*(1-ba)
    orgb=np.where(oa>0,(bl[...,:3]*ba+reg[...,:3]*ra*(1-ba))/np.maximum(oa,1e-6),0)
    res[:,lo:hi]=np.concatenate([orgb,oa*255],2)
    return Image.fromarray(res.clip(0,255).astype('uint8'),'RGBA')
if __name__=="__main__":
    FS=24
    L={ '1':'"비 엄청 오네."','2':'"애들은 아직 안 자려나."','3':'"에미?"','4':'그제야 알 만했다.',
     '6_1':'"저 고물 자전거 탄 이상한 놈, 모르는 사람이지?"','6_2':'"그렇지, 웬 이상한 외국인이네."','6_3':'"아무튼 차 불렀으니까 가자."','6_4':'"어디로 가? 롯폰기?"','6_5':'"칸나도 있잖아. 아자부로 가야지."',
     '6_6':'"넌 뭐야? 뭐라고 하는 거야?"','6_7':'"그 거지 같은 자전거는 또 뭐고?"','6_8':'"쟤 중국인 아니야? 그 자전거 타고 중국으로 돌아가라."','6_9':'"하하하, 그건 무리지. 바다 건너잖아."','6_10':'"중국인이잖아. 알아서 하겠지."',
     '7_1':'"야옹…"','9_1':'"호박씨야… 맛있어."','10_1':'가느다랗고 작은 그 몸은…','10_2':'깃털처럼…','10_3':'가볍고 여렸다.'}
    jobs=[('1_1','1',None),('1_2','1','ALL'),('2_1','2',None),('2_2','2','아직'),('2_3','2','안 자려나'),('3_1','3',None),('3_2','3','DIM'),('4_1','4',None),('4_2','4','알 만했다'),('4_3','4','그제야')]
    jobs+=[(k,k,None) for k in L if '_' in k]
    pairs=[]
    for name,key,mode in jobs:
        o=Image.open(SRC+'VEText_%s.png'%name).convert('RGBA'); s=L[key]
        st=stats(o); ob=st['bbox']
        fs=FS
        # original smaller-font cases: scale by original glyph height
        oh=ob[3]-ob[1]
        if oh<24 and name.startswith('6_'): fs=22
        im,x0,f=outlined(o.size,s,fs,cy=o.height/2-2)
        if mode=='ALL': im=blur_seg(im,0,o.width)
        elif mode=='DIM':
            a=np.asarray(im).astype(float); oa=np.asarray(o).astype(float)
            fac=oa[...,3].max()/255; g=oa[...,:3][oa[...,3]>oa[...,3].max()*0.8].max(0)
            a[...,:3]=a[...,:3]*(g/255); a[...,3]*=fac; im=Image.fromarray(a.astype('uint8'),'RGBA')
        elif mode: 
            a,b=seg_x(s,mode,f,x0); im=blur_seg(im,a,b)
        bb=im.getbbox(); print(name,o.size,ob,bb,'OVER' if bb[0]<1 or bb[2]>o.width-1 else '')
        im.save('new/image/VEText_%s.png'%name); pairs.append(('VEText_'+name,o,im))
    # big gray words
    for name,s,vert in [('5_1','말다툼',False),('5_3','뛰쳐나왔다',False),('5_2','어쩔 줄 몰라',True)]:
        o=Image.open(SRC+'VEText_%s.png'%name).convert('RGBA'); st=stats(o)
        oa=np.asarray(o).astype(float); amax=oa[...,3].max(); col=tuple(int(v) for v in oa[...,:3][oa[...,3]>amax*0.9].mean(0))
        fs=70
        if not vert:
            m=text_mask(o.size,[s],'sansB',fs,cy=o.height/2-2,tracking=22,scale=2)
        else:
            m=Image.new('L',o.size,0); f=font('sansB',fs*2); 
            chars=list(s); hts=[fs*1.3 if c!=' ' else fs*0.42 for c in chars]; tot=sum(hts); y=(o.height-tot)/2
            big=Image.new('L',(o.width*2,o.height*2),0); d=ImageDraw.Draw(big)
            asc,desc=f.getmetrics()
            for c,hh in zip(chars,hts):
                if c!=' ':
                    w=f.getlength(c); d.text((o.width-w/2, y*2+(hh*2-(asc+desc))/2),c,font=f,fill=255)
                y+=hh
            m=big.resize(o.size,Image.LANCZOS)
        im=colorize(m,col,amax/255)
        print(name,o.size,st['bbox'],im.getbbox(),col,amax)
        im.save('new/image/VEText_%s.png'%name); pairs.append(('VEText_'+name,o,im))
    sheet([p for p in pairs if not p[0].endswith('5_2')],'p_ve.png',cellw=700)
    p52=[p for p in pairs if p[0].endswith('5_2')][0]
    side=Image.new('RGB',(200,680),(88,90,110)); side.paste(p52[1],(10,10),p52[1]); side.paste(p52[2],(110,10),p52[2]); side.save('p_ve52.png')

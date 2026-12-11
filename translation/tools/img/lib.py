import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
F='/tmp/ctfonts/'
FONTS={'serif':F+'NotoSerifKR-Regular.otf','serifL':F+'NotoSerifKR-Light.otf','serifM':F+'NotoSerifKR-Medium.otf','serifSB':F+'NotoSerifKR-SemiBold.otf','serifB':F+'NotoSerifKR-Bold.otf',
       'sans':F+'NotoSansKR-Regular.otf','sansL':F+'NotoSansKR-Light.otf','sansM':F+'NotoSansKR-Medium.otf','sansB':F+'NotoSansKR-Bold.otf'}
_fc={}
def font(name,size):
    k=(name,size)
    if k not in _fc: _fc[k]=ImageFont.truetype(FONTS.get(name,name),size)
    return _fc[k]
def text_w(s,f,tracking=0):
    if not tracking: return f.getlength(s)
    return sum(f.getlength(c) for c in s)+tracking*(len(s)-1)
def draw_text(d,xy,s,f,fill,tracking=0,**kw):
    x,y=xy
    if not tracking:
        d.text((x,y),s,font=f,fill=fill,**kw); return
    for c in s:
        d.text((x,y),c,font=f,fill=fill,**kw); x+=f.getlength(c)+tracking
def text_mask(size,lines,fname,fsize,align='center',line_h=None,tracking=0,x0=0,x1=None,cy=None,top=None,shear=0,scale=4,stroke=0):
    """returns L mask (antialiased by supersampling) of text block. lines: list of str. vertical: centered at cy (default image middle) or starting at top"""
    W,H=size; S=scale
    f=font(fname,fsize*S)
    asc,desc=f.getmetrics()
    lh=(line_h or fsize*1.25)*S
    if x1 is None: x1=W
    block=lh*(len(lines)-1)+ (asc+desc)
    if top is None:
        if cy is None: cy=H/2
        y=cy*S-block/2
    else: y=top*S
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    for ln in lines:
        w=text_w(ln,f,tracking*S)
        if align=='center': x=(x0+x1)/2*S-w/2
        elif align=='left': x=x0*S
        else: x=x1*S-w
        draw_text(d,(x,y),ln,f,255,tracking*S,stroke_width=int(stroke*S),stroke_fill=255)
        y+=lh
    if shear:
        im=im.transform(im.size,Image.AFFINE,(1,shear,-shear*H*S/2,0,1,0),resample=Image.BICUBIC)
    return im.resize((W,H),Image.LANCZOS)
def colorize(mask,rgb,alpha=1.0):
    W,H=mask.size
    im=Image.new('RGBA',(W,H),tuple(rgb)+(0,))
    a=mask.point(lambda v:int(v*alpha))
    im.putalpha(a); return im
def over(base,top):
    return Image.alpha_composite(base.convert('RGBA'),top.convert('RGBA'))
def stats(im):
    a=np.asarray(im.convert('RGBA')).astype(float)
    al=a[...,3]
    ys,xs=np.nonzero(al>40)
    if len(xs)==0: return None
    w=al[al>200]
    col=(a[...,:3][al>200]).mean(0) if (al>200).any() else (a[...,:3][al>40]).mean(0)
    return dict(bbox=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1),col=tuple(int(round(c)) for c in col),amax=int(al.max()))
def mask_bbox(mask,th=40):
    a=np.asarray(mask); ys,xs=np.nonzero(a>th)
    return (int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
def sheet(pairs,out,cellw=700,bg=(88,90,110),cols=1):
    """pairs: list of (label, orig, new)"""
    rows=[];
    fl=ImageFont.load_default()
    for label,o,n in pairs:
        ims=[o,n]
        sc=min(1.0,cellw/max(i.width for i in ims))
        ims=[i.resize((max(1,int(i.width*sc)),max(1,int(i.height*sc))),Image.LANCZOS) if sc<1 else i for i in ims]
        h=max(i.height for i in ims)+14
        row=Image.new('RGB',(cellw*2+10,h),bg); d=ImageDraw.Draw(row); d.text((2,0),label,fill=(255,255,0),font=fl)
        for k,i in enumerate(ims):
            row.paste(i.convert('RGBA'),(k*(cellw+10),12),i.convert('RGBA'))
        rows.append(row)
    # arrange rows into columns
    per=(len(rows)+cols-1)//cols
    colims=[]
    for c in range(cols):
        rr=rows[c*per:(c+1)*per]
        if not rr: continue
        ci=Image.new('RGB',(cellw*2+10,sum(r.height for r in rr)),bg); y=0
        for r in rr: ci.paste(r,(0,y)); y+=r.height
        colims.append(ci)
    S=Image.new('RGB',(sum(c.width for c in colims)+10*(len(colims)-1),max(c.height for c in colims)),(0,0,0)); x=0
    for c in colims: S.paste(c,(x,0)); x+=c.width+10
    S.save(out); print(out,S.size)

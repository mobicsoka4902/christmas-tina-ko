import numpy as np
from PIL import Image
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.int16)
def best_offset(ref,other,rng=5):
    H,W=ref.shape[:2]; best=None
    for dy in range(-rng,rng+1):
        for dx in range(-rng,rng+1):
            # other[y+dy,x+dx] ~ ref[y,x]
            y0=max(0,-dy); y1=min(H,other.shape[0]-dy); x0=max(0,-dx); x1=min(W,other.shape[1]-dx)
            a=ref[y0:y1,x0:x1,:3]; b=other[y0+dy:y1+dy,x0+dx:x1+dx,:3]
            d=np.median(np.abs(a-b).sum(2)[::3,::3]) + np.mean(np.minimum(np.abs(a-b).sum(2)[::3,::3],60))
            if best is None or d<best[0]: best=(d,dy,dx)
    return best
def aligned(ref,other,dy,dx):
    H,W=ref.shape[:2]; out=ref.copy()
    y0=max(0,-dy); y1=min(H,other.shape[0]-dy); x0=max(0,-dx); x1=min(W,other.shape[1]-dx)
    out[y0:y1,x0:x1]=other[y0+dy:y1+dy,x0+dx:x1+dx]
    return out
def plate(refp,others,mode='max'):
    ref=load(refp); stack=[ref]
    for p in others:
        o=load(p); d,dy,dx=best_offset(ref,o); print(p.split('/')[-1],'offset',dy,dx,'score',round(float(d),2))
        stack.append(aligned(ref,o,dy,dx))
    st=np.stack(stack)
    lum=st[...,:3].sum(-1)
    idx=lum.argmax(0) if mode=='max' else lum.argmin(0)
    out=np.take_along_axis(st,idx[None,...,None],0)[0]
    out[...,3]=ref[...,3]
    return ref,out,st
if __name__=='__main__':
    B='/tmp/ctimg/'
    ref,out,st=plate(B+'ui_sharedassets4/Config_BasicConfigBG_EN.png',[B+'ui_sharedassets2/Config_BasicConfigBG_TC.png',B+'png_sharedassets3/Config_BasicConfigBG_JP.png',B+'ui_sharedassets1/Config_BasicConfigBG_PC_1227.png'])
    Image.fromarray(out.astype('uint8'),'RGBA').save('plate_basic.png')
    ref,out,st=plate(B+'ui_sharedassets4/Config_SoundConfigBG_EN.png',[B+'ui_sharedassets2/Config_SoundConfigBG_TC.png',B+'png_sharedassets3/Config_SoundConfigBG_JP.png',B+'ui_sharedassets1/Config_SoundConfigBG.png',B+'png_sharedassets3/Config_SoundConfigBG.png'])
    Image.fromarray(out.astype('uint8'),'RGBA').save('plate_sound.png')
    a=Image.open('plate_basic.png'); b=Image.open('plate_sound.png')
    o=Image.new('RGB',(977,946),(60,62,80)); o.paste(a,(0,0),a); o.paste(b,(0,473),b); o.save('z_plates.png')

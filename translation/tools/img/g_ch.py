import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
import json
S='/tmp/ctimg/ui_sharedassets4/'; OUT='new/sa4/'
T={}
for ln in open('/mnt/project-files/christmas-tina/ko_ui/ui.tsv',encoding='utf-8'):
    if ln.startswith('CONFIGSETTING.CHAPTER.TITLE.CH'):
        k,v=ln.rstrip('\n').split('\t'); T[k.split('.CH')[-1]]=v.split('：')[1]
T['19']='여수'
pairs=[]
for k,s in T.items():
    n='Chapter%sName'%k; o=Image.open(S+n+'.png').convert('RGBA'); a=np.asarray(o).copy(); ai=a.astype(int)
    dark=(ai[...,3]>120)&(ai[...,0]<125)
    xs=np.nonzero(dark.max(0))[0]; x0=int(xs.min()); col=tuple(int(v) for v in ai[dark][:, :3].mean(0)); amax=int(ai[dark][:,3].max())
    a[:,x0-2:]=0
    m=text_mask(o.size,[s],'serifM',14,align='left',x0=x0,cy=8.2,tracking=0.5)
    im=over(Image.fromarray(a,'RGBA'),colorize(m,col,amax/255))
    bb=mask_bbox(m); print(n,'x0',x0,col,amax,bb,'OVER' if bb[2]>=o.width else '')
    im.save(OUT+n+'.png'); pairs.append((n,o,im))
# loading atlas
sp=json.load(open('sprites_ch.json'))['ChapterLoadingTex']
o=Image.open(S+'ChapterLoadingTex.png').convert('RGBA'); a=np.asarray(o).copy(); H=o.height
ai=a.astype(int); print('loading colours',np.unique(ai[ai[...,3]>250][:, :3],axis=0)[:5], ai[...,3].max())
lay=Image.new('L',o.size,0)
for name,x,y,w,h,_,_,_,_ in sp:
    if not name.endswith('Title.png'): continue
    k=name[7:-9]; s=T[k]
    top=H-y-h
    a[top:top+h,x:x+w]=0
    fs=15; tr=3.0
    while True:
        f=font('sans',fs*4); tw=text_w(s,f,tr*4)/4+fs*0.2
        if tw<=w-2: break
        if tr>0.6: tr-=0.4
        else: fs-=1
    tile=text_mask((w,h),[s],'sans',fs,cy=h/2-0.6,tracking=tr,shear=0.18)
    lay.paste(tile,(x,top))
    print(name,(x,top,w,h),s,fs,round(tr,1))
im=over(Image.fromarray(a,'RGBA'),colorize(lay,(255,255,255)))
im.save(OUT+'ChapterLoadingTex.png')
sheet(pairs[:36],'p_chname.png',cellw=250,cols=3)
bg=Image.new('RGB',(512,512),(60,62,80)); bg.paste(o,(0,0),o); bg.paste(im,(0,256),im); bg=bg.resize((1024,1024),Image.LANCZOS); bg.save('p_chload.png')

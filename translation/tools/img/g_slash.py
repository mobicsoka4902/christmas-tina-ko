import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
from scipy import ndimage
S='/tmp/ctimg/png/c00/'
K={1:[['"여기가 하라주쿠구나…"']],2:[['내 잘못이 아니야…']],3:[['"징? 그렇구나,','마이클이 아니네… 징… 징…"']],4:[['"자, 자. 칸나, 시작해.','뭘 할 수 있는지 보여 줘."']],5:[['"중국어 할 줄 알아?"']],
6:[['"언니, 빨리 계산해 드려."'],['"네. 최대한 빨리 갖다드릴게요."']],7:[['"뭔데? 너 지금','상황을 알기나 해?"'],['"넌 그냥 잠자코','내가 시키는 대로만 하면 돼."']],8:[['"미안해요… 나 무겁죠…"']],9:[['"그, 그냥 날 내버려 둬…"']],
10:[['"아버지 바람대로 공부했는데…"']],11:[['"나 연습했어…"'],['"중국어 발음은','별로 안 좋을 것 같지만…"']]}
pairs=[]
for n in range(1,12):
    o=Image.open(S+'Slash%02dT.png'%n).convert('RGBA'); a=np.asarray(o).copy()
    al=a[...,3].astype(int); m=(al>=170)&(al<=188)
    lab,k=ndimage.label(m); comps=[]
    for i,sl in enumerate(ndimage.find_objects(lab)):
        sub=(lab[sl]==i+1)
        if sub.sum()>1500: comps.append((sl,sub))
    assert len(comps)==len(K[n]),(n,len(comps))
    W,H=o.size
    newU=[]
    for (sl,sub),lines in zip(comps,K[n]):
        # erase old (dilate 1 to catch AA edge)
        full=np.zeros((H,W),bool); full[sl]=sub; full=ndimage.binary_dilation(ndimage.binary_fill_holes(full),iterations=1)
        a[full]=0
        x0=sl[1].start; y0=sl[0].start; bh=sl[0].stop-y0
        ext=[(int(np.nonzero(r)[0].min()),int(np.nonzero(r)[0].max())) for r in sub]
        nl_old=len(set(ext)); 
        nl_old=max(1,round(bh/28)) if bh<40 else round(bh/ (25.5 if n==7 else 30))
        lh=bh/nl_old
        fs=round(lh*0.66)
        f=font('serifSB',fs*4)
        # if fewer new lines than old, keep vertical start
        U=np.zeros((H,W),bool); T=Image.new('L',(W,H),0)
        pad=round(lh*0.62)
        for j,ln in enumerate(lines):
            w=f.getlength(ln)/4
            ya=int(round(y0+j*lh)); yb=int(round(y0+(j+1)*lh))
            xa=x0; xb=int(round(x0+w+2*pad))
            if xb>W: 
                shift=xb-W; xa-=shift; xb-=shift
            assert xa>=0,(n,ln,xa)
            U[ya:yb,xa:xb]=True
            tm=text_mask((W,H),[ln],'serifSB',fs,align='left',x0=xa+pad,cy=(ya+yb)/2-0.03*fs)
            T=ImageChops.lighter(T,tm)
        newU.append(U)
        border=U&~ndimage.binary_erosion(U,iterations=1,border_value=0)
        t=np.asarray(T).astype(float)/255
        col=255*(1-t)+2*t
        reg=U
        for c in range(3): a[...,c][reg]=col[reg].astype('uint8')
        a[...,3][reg]=179
        a[...,:3][border]=(2,2,1)
    n_im=Image.fromarray(a,'RGBA'); n_im.save('new/image/Slash%02dT.png'%n); pairs.append((n,o,n_im))
    print(n,'ok')
def mk(sel,out,cw):
    tiles=[]
    for n,o,i in sel:
        sc=min(1,cw/i.width); j=i.resize((int(i.width*sc),int(i.height*sc)),Image.LANCZOS)
        t=Image.new('RGB',(cw,j.height+6),(120,70,70)); t.paste(j,(0,0),j); tiles.append(t)
    Ht=sum(t.height for t in tiles); o=Image.new('RGB',(cw,Ht)); y=0
    for t in tiles: o.paste(t,(0,y)); y+=t.height
    o.save(out); print(out,o.size)
mk([p for p in pairs if p[0] in(1,2,3,8,9,10)],'p_sl1.png',760)
mk([p for p in pairs if p[0] in(7,11)],'p_sl2.png',1100)

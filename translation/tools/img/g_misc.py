import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
S='/tmp/ctimg/png/'
pairs=[]
# --- staff
R={1:'원안·시나리오',2:'캐릭터 디자인·원화',3:'음악',4:'주제가',5:'기획·감독·프로듀서',6:'개발'}
for n,s in R.items():
    o=Image.open(S+'c00/StaffText%02d.png'%n).convert('RGBA'); a=np.asarray(o).copy(); al=a[...,3]
    rows=np.nonzero(al.max(1)>40)[0]
    gaps=[r for r in range(rows.min(),rows.max()) if al[r].max()<=40]
    g0,g1=min(gaps),max(gaps)     # gap between label and name
    lab=al[:g0]; xs=np.nonzero(lab.max(0)>40)[0]; ys=np.nonzero(lab.max(1)>40)[0]
    col=tuple(int(v) for v in a[:g0][...,:3][lab>200].mean(0))
    cx=(xs.min()+xs.max()+1)/2; cy=(ys.min()+ys.max()+1)/2; lh=ys.max()+1-ys.min()
    nm=al[g1+1:]; nxs=np.nonzero(nm.max(0)>40)[0]; ncx=(nxs.min()+nxs.max()+1)/2
    a[:g0+1]=0
    fs=40
    m=text_mask(o.size,[s],'serifM',fs,cy=ys.min()+ (rows.min()*0+ 24) ,x0=0,x1=int(2*ncx),tracking=6)
    lay=np.asarray(colorize(m,col)).copy(); lay[g0+1:]=0
    a[:g0+1]=lay[:g0+1]
    im=Image.fromarray(a,'RGBA'); print('staff',n,o.size,'label rows',ys.min(),ys.max(),'gap',g0,g1,'cx',cx,'ncx',ncx,col,mask_bbox(m))
    im.save('new/image/StaffText%02d.png'%n); pairs.append(('Staff%d'%n,o,im))
# --- TEXT3101
o=Image.open(S+'sprite/TEXT3101.png').convert('RGBA'); st=stats(o)
W,H=o.size
m1=text_mask(o.size,['쇼와 엑시올 하라주쿠 빌딩 신축 공사'],'serif',31,cy=16,tracking=3.1)
m2=text_mask(o.size,['시공: 시라이시 건설 주식회사'],'serif',20,cy=157,x0=163-20,x1=645+20+0,tracking=2)
m3=text_mask(o.size,['야마하 부동산 / 다카와 엔지니어링 / HRI 플래닝 / 사쿠라'],'serif',20,cy=247,align='right',x1=823,tracking=2)
m=ImageChops.lighter(ImageChops.lighter(m1,m2),m3); im=colorize(m,st['col']); im.save('new/image/TEXT3101.png'); pairs.append(('TEXT3101',o,im)); print('3101',mask_bbox(m1),mask_bbox(m2),mask_bbox(m3))
# --- e5
o=Image.open(S+'sprite/VEText_e5.png').convert('RGB'); a=np.asarray(o).copy()
bg=a[340:350,300:980].reshape(-1,3).mean(0).round().astype('uint8'); print('e5 bg',bg, a[352:388,328:945].reshape(-1,3).max(0))
a[346:394,320:952]=bg
im=Image.fromarray(a,'RGB').convert('RGBA')
m=text_mask(o.size,['1987년 12월 25일, 크리스마스'],'serif',31,cy=369,tracking=3.1)
im=over(im,colorize(m,(252,251,252))).convert('RGB'); im.save('new/image/VEText_e5.png')
pairs.append(('e5',o.crop((250,330,1030,410)).convert('RGBA'),im.crop((250,330,1030,410)).convert('RGBA')))
# --- EX (jp) : two variants each
sys.path.insert(0,'.')
from g_ve import outlined
for folder,name,s in [('sprite','VEText_1EX','"야옹… 야옹…"'),('sprite','VEText_2EX','"흐음…"'),('extra','VEText_1EX','"야옹… 야옹…"'),('extra','VEText_2EX','"흐음…"')]:
    o=Image.open(S+folder+'/'+name+'.png').convert('RGBA'); st=stats(o)
    fs=22 if o.height<32 else 24
    while True:
        im,x0,f=outlined(o.size,s,fs,cy=o.height/2-2)
        bb=im.getbbox()
        if bb[0]>=1 and bb[2]<=o.width-1: break
        fs-=1
    print(folder,name,o.size,st['bbox'],bb,fs)
    os.makedirs('new/image_'+folder,exist_ok=True); im.save('new/image_%s/%s.png'%(folder,name)); pairs.append((folder+name,o,im))
sheet(pairs,'p_misc.png',cellw=640)

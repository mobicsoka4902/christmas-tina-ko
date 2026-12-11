import sys, os, json, struct, shutil, hashlib, glob
sys.path.insert(0,'/tmp/ctimg/work')
import numpy as np, lz4.block
from PIL import Image
from scipy import ndimage
from UnityPy.export import Texture2DConverter as TC
from ufs import UFS
BASE='/mnt/user-data/uploads/Christmas Tina/ChristmasTina_Data/'
OUTD='/tmp/ctimg/out/'; os.makedirs(OUTD,exist_ok=True)
cat=json.load(open('catalog.json'))
def bleed(im):
    a=np.asarray(im.convert('RGBA')).copy(); al=a[...,3]
    if (al==0).any() and (al>0).any():
        idx=ndimage.distance_transform_edt(al==0,return_distances=False,return_indices=True)
        rgb=a[...,:3][idx[0],idx[1]]; z=al==0; a[...,:3][z]=rgb[z]
    return Image.fromarray(a,'RGBA')
def encode(png,t):
    im=Image.open(png)
    assert im.size==(t['w'],t['h']),(png,im.size,t['w'],t['h'])
    if t['fmt'] in(4,12): im=bleed(im)
    else: im=im.convert('RGB')
    raw,fmt=TC.image_to_texture2d(im,t['fmt'])
    assert int(fmt)==t['fmt'] and len(raw)==t['ssize'],(png,int(fmt),t['fmt'],len(raw),t['ssize'])
    return bytes(raw)
jobs={'sa4':[],'res':[],'image':[]}
# sa4: names with __2 = second occurrence in file order
seen={}
byname={}
for t in cat['sa4']:
    seen[t['name']]=seen.get(t['name'],0)+1
    byname[t['name']+('' if seen[t['name']]==1 else '__%d'%seen[t['name']])]=t
for p in sorted(glob.glob('new/sa4/*.png')):
    jobs['sa4'].append((p,byname[os.path.basename(p)[:-4]]))
rn={t['name']:t for t in cat['res']}
for p in sorted(glob.glob('new/res/*.png')): jobs['res'].append((p,rn[os.path.basename(p)[:-4]]))
imn={}
for t in cat['image']: imn.setdefault(t['name'],[]).append(t)
for p in sorted(glob.glob('new/image/*.png')):
    n=os.path.basename(p)[:-4]; assert len(imn[n])==1,(n,len(imn[n])); jobs['image'].append((p,imn[n][0]))
for folder,key in (('new/image_sprite','/sprite/vetext'),('new/image_extra','/sprite/extra/vetext')):
    for p in sorted(glob.glob(folder+'/*.png')):
        n=os.path.basename(p)[:-4]; tt=[t for t in imn[n] if key in t['container']]; assert len(tt)==1; jobs['image'].append((p,tt[0]))
print({k:len(v) for k,v in jobs.items()})
manifest={}
# ---- plain resS files
for key,fn in (('sa4','sharedassets4.assets.resS'),('res','resources.assets.resS')):
    data=bytearray(open(BASE+fn,'rb').read()); n0=len(data)
    for p,t in jobs[key]:
        assert t['spath'].endswith(fn)
        raw=encode(p,t); data[t['soff']:t['soff']+t['ssize']]=raw
    assert len(data)==n0
    open(OUTD+fn,'wb').write(data)
    manifest[fn]=dict(size=n0,md5=hashlib.md5(data).hexdigest(),orig_md5=hashlib.md5(open(BASE+fn,'rb').read()).hexdigest(),textures=len(jobs[key]))
    print(fn,manifest[fn])
# ---- bundle (surgical block patch)
src=BASE+'StreamingAssets/Windows/image'
u=UFS(src)
node=[n for n in u.nodes if n[3].endswith('.resS')][0]; base_off=node[0]
BS=131072
edits={}   # block index -> list of (offset in block, bytes)
for p,t in jobs['image']:
    raw=encode(p,t); off=base_off+t['soff']
    assert t['soff']+t['ssize']<=node[1]
    pos=0
    while pos<len(raw):
        bi=(off+pos)//BS; bo=(off+pos)%BS; n=min(BS-bo,len(raw)-pos)
        edits.setdefault(bi,[]).append((bo,raw[pos:pos+n])); pos+=n
print('blocks to rewrite',len(edits),'of',len(u.blocks))
f=open(src,'rb'); f.seek(u.data_start)
out_blocks=[]; newinfo=[]
import io
tmp=open(OUTD+'image.data','wb')
same=0
for i,(us,cs,fl) in enumerate(u.blocks):
    comp=f.read(cs)
    if i in edits:
        assert fl&0x3f in(2,3)
        dec=bytearray(lz4.block.decompress(comp,uncompressed_size=us))
        for bo,b in edits[i]: dec[bo:bo+len(b)]=b
        comp=lz4.block.compress(bytes(dec),mode='high_compression',compression=9,store_size=False)
        cs=len(comp)
        if cs>=us: comp=bytes(dec); cs=us; fl=(fl&~0x3f)   # store uncompressed
    tmp.write(comp); newinfo.append((us,cs,fl))
tmp.close()
# rebuild block info
bi=io.BytesIO(); bi.write(u.guid); bi.write(struct.pack('>I',len(newinfo)))
for us,cs,fl in newinfo: bi.write(struct.pack('>IIH',us,cs,fl))
bi.write(struct.pack('>I',len(u.nodes)))
for off,sz,fl,name in u.nodes: bi.write(struct.pack('>QQI',off,sz,fl)); bi.write(name.encode()+b'\0')
raw_bi=bi.getvalue(); assert len(raw_bi)==u.ubi
cbi=lz4.block.compress(raw_bi,mode='high_compression',compression=9,store_size=False)
hdr=b'UnityFS\0'+struct.pack('>I',u.ver)+u.uver.encode()+b'\0'+u.urev.encode()+b'\0'
total=len(hdr)+20+len(cbi)+sum(b[1] for b in newinfo)
assert not (u.flags&0x80)
out=open(OUTD+'image','wb')
out.write(hdr+struct.pack('>QIII',total,len(cbi),len(raw_bi),u.flags)); out.write(cbi)
shutil.copyfileobj(open(OUTD+'image.data','rb'),out,1<<24); out.close(); os.remove(OUTD+'image.data')
assert os.path.getsize(OUTD+'image')==total
print('image bundle',u.size,'->',total)
json.dump(manifest,open(OUTD+'manifest.json','w'),indent=1)

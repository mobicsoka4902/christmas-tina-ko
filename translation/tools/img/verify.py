import sys, os, json, lz4.block, hashlib
sys.path.insert(0,'/tmp/ctimg/work')
from ufs import UFS
BASE='/mnt/user-data/uploads/Christmas Tina/ChristmasTina_Data/'; OUTD='/tmp/ctimg/out/'
cat=json.load(open('catalog.json'))
import glob
def targets(key,names_fn):
    return names_fn
# 1) resS files: every differing byte must be inside a target texture range
def ranges_for(key,pngdir_list):
    r=[]
    seen={}
    for t in cat[key]:
        seen[t['name']]=seen.get(t['name'],0)+1
        nm=t['name']+('' if seen[t['name']]==1 else '__%d'%seen[t['name']])
        t['_nm']=nm
    return r
import numpy as np
def check_plain(fn,key,pngdir):
    a=np.frombuffer(open(BASE+fn,'rb').read(),np.uint8); b=np.frombuffer(open(OUTD+fn,'rb').read(),np.uint8)
    assert len(a)==len(b)
    seen={}; ok=np.zeros(len(a),bool); n=0
    for t in cat[key]:
        seen[t['name']]=seen.get(t['name'],0)+1
        nm=t['name']+('' if seen[t['name']]==1 else '__%d'%seen[t['name']])
        if os.path.exists('%s/%s.png'%(pngdir,nm)): ok[t['soff']:t['soff']+t['ssize']]=True; n+=1
    d=a!=b
    print(fn,'targets',n,'changed bytes',int(d.sum()),'outside targets',int((d&~ok).sum()))
check_plain('sharedassets4.assets.resS','sa4','new/sa4'); check_plain('resources.assets.resS','res','new/res')
# 2) bundle
u0=UFS(BASE+'StreamingAssets/Windows/image'); u1=UFS(OUTD+'image')
assert u0.nodes==u1.nodes and len(u0.blocks)==len(u1.blocks) and u0.guid==u1.guid
node=[n for n in u0.nodes if n[3].endswith('.resS')][0]
tr=[]
names={os.path.basename(p)[:-4] for p in glob.glob('new/image/*.png')}
for t in cat['image']:
    if (t['name'] in names) or (t['name'] in('VEText_1EX','VEText_2EX')): tr.append((node[0]+t['soff'],node[0]+t['soff']+t['ssize']))
tr.sort(); print('target ranges',len(tr))
f0=open(u0.path,'rb'); f0.seek(u0.data_start); f1=open(u1.path,'rb'); f1.seek(u1.data_start)
pos=0; nd=0; bad=0; same_comp=0; h=hashlib.md5()
import bisect
starts=[r[0] for r in tr]
for (us,cs0,fl0),(us1,cs1,fl1) in zip(u0.blocks,u1.blocks):
    assert us==us1
    c0=f0.read(cs0); c1=f1.read(cs1)
    if c0==c1: same_comp+=1
    else:
        d0=lz4.block.decompress(c0,uncompressed_size=us); d1=lz4.block.decompress(c1,uncompressed_size=us) if fl1&0x3f else c1
        x=np.frombuffer(d0,np.uint8)!=np.frombuffer(d1,np.uint8)
        for off in np.nonzero(x)[0]:
            g=pos+int(off); i=bisect.bisect_right(starts,g)-1
            if i<0 or not (tr[i][0]<=g<tr[i][1]): bad+=1
        nd+=int(x.sum())
    pos+=us
assert f1.read()==b'' 
print('blocks identical (compressed):',same_comp,'/',len(u0.blocks),'changed bytes',nd,'outside targets',bad)

import csv,sys,re,collections,os
rows=list(csv.reader(open('/mnt/project-files/christmas-tina/src_en/script_en.tsv',encoding='utf-8'),delimiter='\t'))[1:]
cnt=collections.Counter(); idx=[]
for r in rows:
    ch=re.search(r'(\d+)',r[0]).group(1); cnt[ch]+=1; idx.append((ch,cnt[ch],r[5]))
ko={}
for ch in cnt:
    p='/mnt/project-files/christmas-tina/ko/ch%s.tsv'%ch
    for ln in open(p,encoding='utf-8'):
        n,_,t=ln.rstrip('\n').partition('\t')
        if n.isdigit(): ko[(ch,int(n))]=t
def find(q,ctx=0,chs=None):
    out=[]
    for i,(ch,n,t) in enumerate(idx):
        if chs and ch not in chs: continue
        if q.lower() in t.lower():
            for j in range(i-ctx,i+ctx+1):
                c,m,tt=idx[j]; out.append((c,m,tt,ko.get((c,m))))
    return out
if __name__=='__main__':
    for q in sys.argv[1:]:
        print('##',q)
        for c,m,t,k in find(q): print(' ',c,m,'|',t,'|',k)

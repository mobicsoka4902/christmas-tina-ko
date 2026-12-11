# 번역 검사: python3 -I check.py <chapter 번호>
import csv,sys,re
n=int(sys.argv[1])
src=[r for r in csv.DictReader(open('/mnt/project-files/christmas-tina/src_en/script_en.tsv',encoding='utf-8'),delimiter='\t') if r['book']=='WinterChapter%02d.book'%n]
ko={}
for ln in open('/mnt/project-files/christmas-tina/ko/ch%02d.tsv'%n,encoding='utf-8'):
    ln=ln.rstrip('\n')
    if not ln: continue
    i,t=ln.split('\t',1)
    if int(i) in ko: print('dup',i)
    ko[int(i)]=t
import os
exc=set()
xp='/mnt/project-files/christmas-tina/ko/exceptions.txt'
if os.path.exists(xp):
    for ln in open(xp,encoding='utf-8'):
        m=re.match(r'(\d+):(\d+)',ln)
        if m and int(m.group(1))==n: exc.add(int(m.group(2)))
err=0
for i,r in enumerate(src,1):
    e=r['text']
    if i not in ko: print('missing',i); err+=1; continue
    k=ko[i]
    if e.startswith('\\n')!=k.startswith('\\n'): print('lead \\n',i,e,'|',k); err+=1
    if e.startswith(' ')!=k.startswith(' '): print('lead space',i,repr(e),'|',repr(k)); err+=1
    if e.count('\\n')!=k.count('\\n'): print('count \\n',i,e,'|',k); err+=1
    if i in exc: continue
    if (e.lstrip('\\n').startswith('"'))!=(k.lstrip('\\n').startswith('"')): print('quote',i,e,'|',k); err+=1
    if k.count('"')%2!=e.count('"')%2: print('odd quote',i,k); err+=1
    if re.search(r'[A-Za-z]{4,}',k): print('latin?',i,k)
    if '\t' in k: print('tab',i)
extra=set(ko)-set(range(1,len(src)+1))
if extra: print('extra',sorted(extra)); err+=1
print('ch%02d: %d/%d lines, %d errors'%(n,len(ko),len(src),err))

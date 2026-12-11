# Christmas Tina 한글패치 빌드
# 사용: python3 -I build.py <원본 ChristmasTina_Data 폴더> <출력 폴더>
#  - StreamingAssets/Windows/script  : ko/chNN.tsv 를 Text 칸에 넣고 lz4 로 다시 묶음
#  - resources.assets                : ko_ui/ui.tsv 를 *TextEN TextAsset 에 넣음
import UnityPy, sys, os, re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=sys.argv[1].rstrip('/'); out=sys.argv[2].rstrip('/')
os.makedirs(out+'/StreamingAssets/Windows',exist_ok=True)

# ---------- 대본 ----------
env=UnityPy.load(src+'/StreamingAssets/Windows/script')
books={}
for o in env.objects:
    if o.type.name=='MonoBehaviour':
        t=o.read_typetree()
        if 'importGridList' in t and re.match(r'WinterChapter\d+\.book$',t['m_Name']): books[t['m_Name']]=(o,t)
total=0
for name in sorted(books):
    o,t=books[name]
    n=int(re.search(r'(\d+)',name).group(1))
    ko={}
    for ln in open('%s/ko/ch%02d.tsv'%(ROOT,n),encoding='utf-8'):
        ln=ln.rstrip('\n')
        if not ln: continue
        i,s=ln.split('\t',1); ko[int(i)]=s
    i=0
    for g in t['importGridList']:
        h=g['rows'][0]['strings']
        if 'Text' not in h: continue
        ti=h.index('Text')
        for r in g['rows'][1:]:
            s=r['strings']
            if len(s)>ti and s[ti]:
                i+=1
                s[ti]=ko[i]
    assert i==len(ko),(name,i,len(ko))
    o.save_typetree(t); total+=i
open(out+'/StreamingAssets/Windows/script','wb').write(env.file.save(packer='lz4'))
print('script:',total,'lines')

# ---------- UI 글 ----------
ui={}
for ln in open(ROOT+'/ko_ui/ui.tsv',encoding='utf-8'):
    ln=ln.rstrip('\n')
    if not ln or ln.startswith('#'): continue
    k,v=ln.split('\t',1); ui[k]=v
LABEL=[('Composed·Mixed：','작곡·믹싱：'),('Composed：','작곡：'),('Chorus：','코러스：'),('Vocal：','보컬：'),
       ('Lyrics：','작사：'),('English Pronounciation Guide：','영어 발음 지도：'),('Chinese Pronounciation Guide：','중국어 발음 지도：'),
       ('【Lyrics】','【가사】'),('"Song of the City\\n"','"도시의 노래\\n"')]
env=UnityPy.load(src+'/resources.assets')
used=set(); n=0
for o in env.objects:
    if o.type.name!='TextAsset': continue
    d=o.read()
    if d.m_Name not in('ChapterTextEN','SystemTextEN','SoundTitleEN','SoundDescEN'): continue
    txt=d.m_Script
    if isinstance(txt,bytes): txt=txt.decode('utf-8')
    txt=txt.encode('utf-8','surrogateescape').decode('utf-8')
    def rep(m):
        k=m.group(1)
        if k in ui:
            used.add(k); return 'msgctxt "%s"%smsgstr "%s"'%(k,m.group(2),ui[k])
        return m.group(0)
    new=re.sub(r'msgctxt "([^"]+)"(\r?\n)msgstr "[^"\r\n]+"',rep,txt)
    if d.m_Name=='SoundDescEN':
        for a,b in LABEL:
            assert a in new,a
            new=new.replace(a,b)
    assert new!=txt,d.m_Name
    d.m_Script=new.encode('utf-8').decode('utf-8','surrogateescape')
    d.save(); n+=1
assert n==4,n
miss=set(ui)-used
assert not miss,miss
open(out+'/resources.assets','wb').write(env.file.save())
print('resources.assets: %d TextAssets, %d strings'%(n,len(used)))

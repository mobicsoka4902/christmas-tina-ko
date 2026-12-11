# Christmas Tina (Utage) 대사 추출: script 번들 -> TSV (book, grid, rowIndex, pagectrl, voice, text)
# 사용: python3 -I extract.py <script 번들 경로> <out.tsv>
import UnityPy,sys,csv
env=UnityPy.load(sys.argv[1])
books={}
for o in env.objects:
    if o.type.name=='MonoBehaviour':
        t=o.read_typetree()
        if 'importGridList' in t: books[t['m_Name']]=t
w=csv.writer(open(sys.argv[2],'w',encoding='utf-8',newline=''),delimiter='\t',quoting=csv.QUOTE_MINIMAL)
w.writerow(['book','grid','row','pagectrl','voice','text'])
n=0
for name in sorted(books):
    for g in books[name]['importGridList']:
        h=g['rows'][0]['strings']
        if 'Text' not in h: continue
        ti=h.index('Text'); pi=h.index('PageCtrl'); vi=h.index('Voice')
        for r in g['rows'][1:]:
            s=r['strings']
            if len(s)>ti and s[ti]:
                w.writerow([name,g['name'].split(':')[-1],r['rowIndex'],s[pi] if len(s)>pi else '',s[vi] if len(s)>vi else '',s[ti]]); n+=1
print(n,'lines')

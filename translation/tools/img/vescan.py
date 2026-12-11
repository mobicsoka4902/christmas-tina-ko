import UnityPy,re,sys
env=UnityPy.load('/mnt/project-files/christmas-tina/build/orig/script')
pat=re.compile(sys.argv[1])
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    t=o.read_typetree()
    if 'importGridList' not in t or not re.match(r'WinterChapter\d+',t['m_Name']): continue
    for g in t['importGridList']:
        rows=g['rows']; h=rows[0]['strings']; ti=h.index('Text') if 'Text' in h else None
        last=''
        for i,r in enumerate(rows[1:]):
            s=r['strings']
            if ti is not None and len(s)>ti and s[ti]: last=s[ti]
            if any(pat.search(x) for x in s):
                nxt=''
                for r2 in rows[i+2:i+12]:
                    s2=r2['strings']
                    if ti is not None and len(s2)>ti and s2[ti]: nxt=s2[ti]; break
                print(t['m_Name'][13:15],r['rowIndex'],[x for x in s if x][:9],'| prev:',last[:60],'| next:',nxt[:60])

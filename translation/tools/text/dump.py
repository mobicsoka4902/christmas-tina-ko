# 번역용 보기: python3 -I dump.py <chapter 번호> [시작 [끝]]  ->  N|화자|쪽| 원문
import csv,sys
S={'kanna':'K','jin':'J','emi':'E','sakura':'S','kou':'X','mob':'M','':'-'}
P={'InputBr':'B','':'.','Input':'I','Next':'N','Br':'b','BrPage':'P'}
rows=[r for r in csv.DictReader(open('/mnt/project-files/christmas-tina/src_en/script_en.tsv',encoding='utf-8'),delimiter='\t') if r['book']=='WinterChapter%02d.book'%int(sys.argv[1])]
a=int(sys.argv[2]) if len(sys.argv)>2 else 1
b=int(sys.argv[3]) if len(sys.argv)>3 else len(rows)
g=None
for i,r in enumerate(rows,1):
    if i<a or i>b: continue
    if r['grid']!=g: g=r['grid']; print('## scene',g)
    print('%d|%s%s|%s'%(i,S[r['voice'].split('/')[0]],P[r['pagectrl']],r['text']))
print('total',len(rows))

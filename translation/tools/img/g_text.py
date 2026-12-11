import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
import glob
SRC='/tmp/ctimg/png/sprite/'
T={'0101':'사쿠라이 칸나, 일본, 1987년','0102':'쇼와 62년 7월 13일','0103':'징샤오란, 중국, 1987년','0104':'쇼와 62년 8월 31일','0105':'독백','0106':'쇼와 62년 겨울','0107':'중국, 1987년',
'0201':'쇼와 62년 12월','0202':'1987년 12월','2001':'징, 소년 시절, 중국','2201':'옛 역사, 11월 2일','2301':'사쿠라이 칸나, 1988년 11월 중순','2401':'장, 1973년 겨울','2402':'장샤오모, 1978년','2403':'장샤오모, 1988년',
'2501':'사쿠라이 칸나, 11월 28일','2601':'징샤오란, 중국, 1974년','2602':'12월 25일','2603':'섣달그믐','2604':'징, 옛 역사','2701':'1988년, 혹독한 겨울','2801':'다케시타 거리, 12월 3일','2901':'도쿄, 1988년 12월 11일',
'3001':'징샤오란, 1988년 12월 18일','3002':'옛 역사, 12월 21일 밤','3102':'1988년 12월 24일 23시 55분'}
pairs=[]
for k,s in T.items():
    o=Image.open(SRC+'TEXT%s.png'%k).convert('RGBA'); st=stats(o)
    b=st['bbox']; h=b[3]-b[1]
    fs=31 if k not in('2603','2701','3002') else 27
    cy=o.height/2-1 if k!='3102' else (b[1]+b[3])/2
    m=text_mask(o.size,[s],'serif',fs,cy=cy-0.04*fs,tracking=fs*0.1)
    n=colorize(m,st['col'])
    mb=mask_bbox(m)
    print(k,o.size,b,st['col'],fs,mb, 'OVER' if mb[0]<2 or mb[2]>o.width-2 else '')
    n.save('new/image/TEXT%s.png'%k); pairs.append(('TEXT'+k,o,n))
sheet(pairs,'p_text.png',cellw=700,cols=1)

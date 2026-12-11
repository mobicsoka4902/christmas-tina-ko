import sys; sys.path.insert(0,'/tmp/ctimg/work')
from lib import *
import cv2
from scipy import ndimage
S='/tmp/ctimg/ui_sharedassets4/'; OUT='new/sa4/'
o=Image.open(S+'PCSlashTip_EN.png').convert('RGBA'); a=np.asarray(o).copy()
def erase_light(rect,thr=70):
    x0,y0,x1,y1=rect; pad=8
    sub=a[y0-pad:y1+pad,x0-pad:x1+pad,:3].copy(); lum=cv2.cvtColor(sub,cv2.COLOR_RGB2GRAY)
    m=np.zeros(lum.shape,bool); m[pad:-pad,pad:-pad]=lum[pad:-pad,pad:-pad]>thr
    m=ndimage.binary_dilation(m,iterations=2)
    a[y0-pad:y1+pad,x0-pad:x1+pad,:3]=cv2.inpaint(sub,(m*255).astype(np.uint8),4,cv2.INPAINT_TELEA)
lum=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2GRAY)
box=lum[230:460,770:1210]; ys,xs=np.nonzero(box>150); print('text extent',xs.min()+770,ys.min()+230,xs.max()+770,ys.max()+230)
erase_light((772,232,870,276))
erase_light((772,296,1205,442))
im=Image.fromarray(a,'RGBA')
m1=text_mask(o.size,['도움말'],'serifM',24,align='left',x0=780,cy=254)
body=['게임에 몰입할 수 있도록 저장, 백로그 같은','기능은 화면 오른쪽 아래에 숨겨 두었어요.','커서를 그쪽으로 옮기면 버튼이 나타나요.','설정에서 항상 보이게 고정할 수도 있어요.']
m2=text_mask(o.size,body,'serifSB',18.5,align='left',x0=780,top=306,line_h=31,tracking=0.3)
print(mask_bbox(m1),mask_bbox(m2))
im=over(im,colorize(ImageChops.lighter(m1,m2),(245,245,245)))
im.save(OUT+'PCSlashTip_EN.png')
c=(740,200,1240,470)
pv=Image.new('RGB',(1000,270)); pv.paste(o.crop(c).convert('RGB'),(0,0)); pv.paste(im.crop(c).convert('RGB'),(500,0)); pv.save('p_tip.png')

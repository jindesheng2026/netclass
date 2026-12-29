# -*- coding: utf-8 -*-
import pymupdf, os
from PIL import Image
OUT=r'E:\jin\netclass\data\export'
# 1) 页图
for path,page,label in [
  (r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\冀教版\【冀教】八上数学单元检测-新版\第14章 实数（提升卷）.pdf',0,'737600_p1'),
  (r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf',0,'737469_p1')]:
    d=pymupdf.open(path)
    pg=d[page]
    pm=pg.get_pixmap(dpi=150)
    p=os.path.join(OUT,label+'.png')
    pm.save(p); print(p, pm.width, pm.height)
    d.close()
# 2) 26658 找页
path=r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2022-2023学年深圳市南山实验教育集团8上期中数学试卷+答案.pdf'
d=pymupdf.open(path)
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'x+1' in t or u'立方根' in t:
        if u'立方根是' in t and u'x' in t:
            pm=pg.get_pixmap(dpi=150); p=os.path.join(OUT,'26658_p%d.png'%(i+1)); pm.save(p)
            print('page',i+1,p)
            print(t[:600])
            break
d.close()
# 3) 733108 图拼
files=['p733108_099.png','p733108_590.png','p733108_591.png','p733108_592.png','p733108_593.png']
tiles=[]
for fn in files:
    p=os.path.join(r'E:\jin\netclass\data\media\733108',fn)
    if not os.path.exists(p): print('MISS',fn); continue
    im=Image.open(p).convert('RGB')
    w,h=im.size
    sc=2.0 if h<60 else 1.0
    im=im.resize((int(w*sc),int(h*sc)), Image.LANCZOS)
    tiles.append((im,fn))
W=max(t[0].size[0] for t in tiles)+20
H=sum(t[0].size[1]+30 for t in tiles)+20
cv=Image.new('RGB',(W,H),'white'); from PIL import ImageDraw
d2=ImageDraw.Draw(cv); y=8
for im,fn in tiles:
    d2.text((8,y),fn,fill=(0,0,0)); cv.paste(im,(8,y+16)); y+=im.size[1]+30
p=os.path.join(OUT,'1679135_图目视.png'); cv.save(p); print(p,cv.size)

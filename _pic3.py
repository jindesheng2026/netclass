# -*- coding: utf-8 -*-
import os, json
from PIL import Image, ImageDraw, ImageFont
def font(sz):
    for p in [r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf']:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
f=font(15)

groups=[(736832,['p736832_019.png','p736832_020.png','p736832_021.png']),
        (17538,['p17538_118.png','p17538_119.png','p17538_120.png','p17538_121.png','p17538_122.png','p17538_123.png'])]

cells=[]
for rid,fns in groups:
    for fn in fns:
        p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
        if not os.path.exists(p):
            cells.append((rid,fn,None)); continue
        im=Image.open(p).convert('RGB')
        w,h=im.size
        s=min(1.0, 380.0/w, 260.0/h)
        im=im.resize((max(1,int(w*s)),max(1,int(h*s)),), Image.LANCZOS)
        cells.append((rid,fn,im))

# 检查 737008 解析图是否存在
print('== 737008 解析引用图存在性 ==')
for n in range(564,568):
    fn='p737008_%03d.png'%n
    p=os.path.join(r'E:\jin\netclass\data\media','737008',fn)
    print(' ',fn,'exists' if os.path.exists(p) else 'MISSING')

# 拼图
CW,CH=400,320
cols=3
rows=(len(cells)+cols-1)//cols
canvas=Image.new('RGB',(CW*cols, CH*rows),'white')
d=ImageDraw.Draw(canvas)
for i,(rid,fn,im) in enumerate(cells):
    cx=(i%cols)*CW; cy=(i//cols)*CH
    d.text((cx+6,cy+4),'%s/%s'%(rid,fn),fill=(0,0,0),font=f)
    if im is None:
        d.text((cx+6,cy+40),'MISSING',fill=(200,0,0),font=f)
    else:
        canvas.paste(im,(cx+8,cy+24))
    d.rectangle((cx,cy,cx+CW-1,cy+CH-1),outline=(210,210,210))
out=r'E:\jin\netclass\data\export\1777822_1778954_1262099_图目视_20261214.png'
canvas.save(out,optimize=True)
print('saved',out,os.path.getsize(out))

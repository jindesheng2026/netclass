import os
from PIL import Image, ImageDraw, ImageFont
FB="C:/Windows/Fonts/msyhbd.ttc"; F="C:/Windows/Fonts/msyh.ttc"
f_t=ImageFont.truetype(FB,32); f_s=ImageFont.truetype(F,13); f_l=ImageFont.truetype(FB,14)
D=r"E:\jin\netclass\data\media\26811"
ns=[f"p26811_{i}.png" for i in range(186,223)]
ns=[n for n in ns if os.path.exists(os.path.join(D,n))]
COL=8; CW=212; CH=128; ROWS=(len(ns)+COL-1)//COL
W=COL*CW+40; H=60+ROWS*CH+40+50
img=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(img)
d.text((20,14),"#1284611：一道题挂了 %d 张公式图（每张是一个 MathType 公式对象导出的 PNG）"%len(ns),font=f_t,fill=(20,20,20))
d.text((20,46),"中位 82×78 px；题干实际是「如图，[AD⊥BC]中，[AB=AC]，[AD]垂直平分[BC]…」这样的图文流",font=f_l,fill=(90,90,90))
for i,n in enumerate(ns):
    r,c=divmod(i,COL); x=20+c*CW; y=60+r*CH
    d.rectangle([x+2,y+2,x+CW-6,y+CH-6],outline=(225,225,225))
    im=Image.open(os.path.join(D,n)).convert("RGB")
    mw,mh=im.width,im.height
    sc=min(1.0,(CW-24)/mw,(CH-46)/mh)
    if mh>0: im=im.resize((max(1,int(mw*sc)),max(1,int(mh*sc))))
    img.paste(im,(x+12,y+8))
    d.text((x+10,y+CH-30),"%s  %d×%d"%(n.replace("p26811_","").replace(".png",""),mw,mh),font=f_s,fill=(140,140,140))
img.save(r"E:\jin\netclass\data\export\图太小_1284611网格_20261212.png"); print("OK",img.size)

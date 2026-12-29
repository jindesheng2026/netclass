import sqlite3
from PIL import Image, ImageDraw, ImageFont
SRC=r"E:\jin\netclass\data\media\review\737572_q1943475.png"
OUT=r"E:\jin\netclass\data\export\解析错误_1943475对照_20261212.png"
FB="C:/Windows/Fonts/msyhbd.ttc"; F="C:/Windows/Fonts/msyh.ttc"
f_t=ImageFont.truetype(FB,34); f_h=ImageFont.truetype(FB,22); f_b=ImageFont.truetype(F,20); f_s=ImageFont.truetype(F,15)
W=1780
left=Image.open(SRC).convert("RGB").crop(lambda im: im.getbbox()) if False else Image.open(SRC).convert("RGB")
lw=840; left=left.resize((lw,int(left.height*lw/left.width)))
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=60); c.row_factory=sqlite3.Row
q=c.execute("select stem,options,answer,seq from questions where id=1943475").fetchone()
L=[]
L.append(("stem：",(120,120,120)))
for i in range(0,len(q["stem"]),26): L.append((q["stem"][i:i+26],(30,30,30)))
L.append(("options：",(120,120,120)))
for i in range(0,len(q["options"]),26): L.append((q["options"][i:i+26],(30,30,30)))
L.append(("answer：B   ✓ 答案本身正确，错的是题面公式",(0,110,60)))
H=116+left.height+18+12+34+len(L)*32+50
img=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(img)
d.text((24,18),"#1943475 解析错误：原卷 vs 库内文本",font=f_t,fill=(20,20,20))
d.rectangle([20,68,W-20,H-16],outline=(200,200,200),width=1)
d.text((40,80),"原卷（卷 737572 第 14 题，公式是图形对象）",font=f_h,fill=(0,90,160))
img.paste(left,(40,112))
y=112+left.height+18
d.line([20,y,W-20,y],fill=(200,200,200)); y+=14
d.text((40,y),"库内（组卷实际用的文本，ϐ 根号/绝对值/上标全丢）",font=f_h,fill=(170,30,30)); y+=36
for t,col in L:
    d.text((46,y),t,font=f_b,fill=col); y+=32
img.save(OUT); print("OK",img.size)

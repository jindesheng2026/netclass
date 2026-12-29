import sqlite3, sys
sys.path.insert(0,".")
from PIL import Image, ImageDraw, ImageFont
SRC=r"E:\jin\netclass\data\media\review\737572_q1943475.png"
OUT=r"E:\jin\netclass\data\export\解析错误_1943475对照_20261212.png"
F="C:/Windows/Fonts/msyh.ttc"; FB="C:/Windows/Fonts/msyhbd.ttc"
f_t=ImageFont.truetype(FB,34); f_h=ImageFont.truetype(FB,22); f_b=ImageFont.truetype(F,20); f_s=ImageFont.truetype(F,15)
W=1780
left=Image.open(SRC).convert("RGB")
lw=820; left=left.resize((lw,int(left.height*lw/left.width)))

db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=60); c.row_factory=sqlite3.Row
q=c.execute("select stem,options,answer from questions where id=1943475").fetchone()
r=c.execute("select name,id from resources where id=737572").fetchone()

lines=[("库内 stem：",None)]
stem=q["stem"]; 
import textwrap
for i in range(0,len(stem),22):
    lines.append((stem[i:i+22],None))
lines.append(("库内 options：",None))
for i in range(0,len(q["options"]),22):
    lines.append((q["options"][i:i+22],None))
lines.append(("库内 answer："+q["answer"]+"  （答案本身正确）",None))

rh=40+len(lines)*30+20
H=max(left.height+120, rh+110)+70
img=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(img)
d.text((24,18),"#1943475 解析错误：原卷 vs 库内文本",font=f_t,fill=(20,20,20))
d.rectangle([20,68,W-20,H-16],outline=(200,200,200),width=1)
d.text((40,84),"原卷（卷 737572 第14题）",font=f_h,fill=(0,90,160))
img.paste(left,(40,116))
y=116+left.height+18
d.line([20,y,W-20,y],fill=(200,200,200)); y+=12
d.text((40,y),"库内（组卷实际用的文本）",font=f_h,fill=(170,30,30)); y+=34
for t,_ in lines:
    d.text((44,y),t,font=f_b,fill=(30,30,30)); y+=30
img.save(OUT)
print("OK",OUT,img.size)

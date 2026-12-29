import sqlite3
from PIL import Image, ImageDraw, ImageFont
FB="C:/Windows/Fonts/msyhbd.ttc"; F="C:/Windows/Fonts/msyh.ttc"
f_t=ImageFont.truetype(FB,34); f_h=ImageFont.truetype(FB,21); f_b=ImageFont.truetype(F,18); f_s=ImageFont.truetype(FB,16)
R=r"E:\jin\netclass\data\media\review"; M=r"E:\jin\netclass\data\media\26982"
OUT=r"E:\jin\netclass\data\export\图错_1286136对照_20261212.png"
W=1780
p8=Image.open(f"{R}\\26982_q1286135.png").convert("RGB").crop((0,0,1260,230))
p9=Image.open(f"{R}\\26982_q1286136.png").convert("RGB").crop((0,0,1260,420))
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=60); c.row_factory=sqlite3.Row
q=c.execute("select stem,images from questions where id=1286136").fetchone()
lw=860
p8=p8.resize((lw,int(p8.height*lw/p8.width))); p9=p9.resize((lw,int(p9.height*lw/p9.width)))
g1=Image.open(f"{M}\\p26982_x1_8_225.png").convert("RGB")
g2=Image.open(f"{M}\\p26982_x2_1_104.png").convert("RGB")
gh=160
g1=g1.resize((int(g1.width*gh/g1.height),gh)); g2=g2.resize((int(g2.width*gh/g2.height),gh))
H=104+p8.height+22+p9.height+110+gh+90
img=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(img)
d.text((24,18),"#1286136 图错了：几何题背上上一题的分式图",font=f_t,fill=(20,20,20))
d.rectangle([20,64,W-20,H-14],outline=(200,200,200),width=1)
d.text((36,72),"原卷（卷 26982，第 8 / 9 题）",font=f_h,fill=(0,90,160))
img.paste(p8,(36,102)); img.paste(p9,(36,102+p8.height+22))
y=102+p8.height+22+p9.height+22
d.line([20,y,W-20,y],fill=(210,210,210)); y+=12
d.text((36,y),"库内第 9 题：stem 内联的是上一题的图，真图只在 images 里没内联",font=f_h,fill=(170,30,30)); y+=32
for i in range(0,len(q["stem"]),52):
    d.text((40,y),q["stem"][i:i+52],font=f_b,fill=(40,40,40)); y+=26
d.text((40,y),'images: '+q["images"],font=f_b,fill=(90,90,90)); y+=34
yy=y+8
img.paste(g1,(70,yy)); d.text((70,yy+gh+8),"错：p26982_x1_8_225 = k/(x−1)，属第 8 题",font=f_s,fill=(180,20,20))
img.paste(g2,(470,yy+14)); d.text((470,yy+14+gh+8),"对：p26982_x2_1_104 = 第 9 题真几何图",font=f_s,fill=(0,120,60))
d.text((790,yy+8),"原因：题 8 在第 1 页末、题 9 在第 2 页首，",font=f_b,fill=(40,40,40))
d.text((790,yy+36),"切题按 y 区间分图，第 1 页最后一张图同时",font=f_b,fill=(40,40,40))
d.text((790,yy+64),"判给了题 8 和题 9（重复分配）；而第 2 页",font=f_b,fill=(40,40,40))
d.text((790,yy+92),"顶部真几何图反而没被内联进 stem。",font=f_b,fill=(40,40,40))
img.save(OUT); print("OK",img.size)

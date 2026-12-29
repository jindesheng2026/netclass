from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s,b=False): return ImageFont.truetype(F,s,index=0)
W=1500
def wrap(d,t,ft,mw):
    out=[];line=""
    for ch in t:
        if d.textlength(line+ch,font=ft)<=mw: line+=ch
        else: out.append(line); line=ch
    if line: out.append(line)
    return out
im=Image.new("RGB",(W,1000),"#f7f5ef"); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,96],fill="#123a5e")
d.text((36,24),"#2129761 · 广告图占位 + 真图跑进答案",font=f(33,True),fill="white")
d.text((36,66),"七下第2章相交线与平行线章节训练 · 第17题 · 55°",font=f(19),fill="#a8c6e0")
y=120
LEFT=[("× 题干", [
 "如图，已知 AB∥CD，BE 平分∠ABC，DE 平分∠ADC，∠BAD＝70°，∠BCD＝40°，则 ∠BED 的度数为　．",
 "【二维码图 p5_5】【机构logo p5_4】",
 "答案：55°．【几何图 p20_3】  ← 真正的图被塞进答案字段",
 "解析：只有一句【点评】，分析与解答全空"]),
("√ 修后", [
 "题干保留文字，摘掉二维码与「曹老师数学」logo，挂回几何图 p739843_p20_3.png",
 "答案：55°（纯文字）",
 "解析：补全角平分线 + 内角和推导，落到 ∠E＝1/2(∠BAD+∠BCD)＝55°"])
]
for title,lines in LEFT:
    d.text((36,y),title,font=f(26,True),fill="#123a5e"); y+=40
    for ln in lines:
        ls=wrap(d,ln,f(21),W-140); h=len(ls)*31+20
        col="#9d2f2f" if title.startswith("×") else "#1d6b45"
        d.rounded_rectangle([36,y,W-36,y+h],8,fill=("#fff0ee" if title.startswith("×") else "#eef7f1"),outline=col,width=2)
        yy=y+9
        for l2 in ls: d.text((54,yy),l2,font=f(21),fill=col); yy+=31
        y+=h+8
    y+=12
k=[("3","垃圾图摘除"),("1","真图归位"),("21","该卷题数"),("2,457","答案孤图的题")]
w=(W-72-3*14)//4
d.rounded_rectangle([36,y,W-36,y+126],10,fill="#123a5e")
for i,(v,lb) in enumerate(k):
    cx=48+i*(w+14); d.text((cx+10,y+20),v,font=f(34,True),fill="#ffd966"); d.text((cx+10,y+70),lb,font=f(19),fill="white")
y+=148
d.rounded_rectangle([36,y,W-36,y+150],10,fill="#fdf3dd",outline="#d9a441",width=2)
d.text((54,y+14),"这批卷（初一数学单元同步讲练·曹老师数学）每页页脚印二维码 + 机构logo，抽取时按图片顺序抓进了题干。",font=f(19),fill="#6b4b12")
d.text((54,y+46),"图像识别：宽高比接近 1:1 且二值化后只有纯黑白两色 → 二维码；整幅彩色书法字 → 机构 logo，都不是题目图。",font=f(19),fill="#6b4b12")
d.text((54,y+78),"全库 answer 含【IMG:】 26,160 题，其中 2,457 题 stem 完全没有图 —— 图很可能被错放到答案里。",font=f(19),fill="#6b4b12")
y+=170
d.text((36,y),"E:\\jin\\netclass\\data\\export\\广告图_2129761_20261214.png",font=f(16),fill="#8a8574")
im=im.crop((0,0,W,y+40)); o=r"E:\jin\netclass\data\export\广告图_2129761_20261214.png"; im.save(o); print(o,im.size)

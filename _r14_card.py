from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s): return ImageFont.truetype(F,s)
W=1560; PAD=46
rows=[
 ("T","专题07 整式加减应用（教师版·docx）第6题 变式2-1"),
 ("X","stem 的表格只剩表头两列「| 单件利润／元 | 销量／件」，三行数据（第1单 a/2、第2单 b/4、第3单 c/4）全丢"),
 ("_","      三个小问的公式全变成 WMF 占位：少「146.wmf」元、少「147.wmf」件"),
 ("_","      answer 两处答案也是 wmf（148/149）；analysis 里 12 张 wmf 串成一片，读不出式子"),
 ("V","表格按原卷还原为 4 行 3 列（表头 + 第1/2/3单），答案写成 (a+b-c) 元、"),
 ("_","(1/5 b + 3/5 c) 元；解析完整还原：(2a+4b+4c)-(a+3b+5c)=a+b-c；"),
 ("_","(2a+4b+4c)/10-(a+b-c)/5 = 1/5 b+3/5 c"),
 ("_","16 张 wmf 全部文字化，images 清空；渲染层已验证输出 <table> 4 行、无多余分隔行"),
]
HDR=96
im=Image.new("RGB",(W,1200),"#ffffff"); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,HDR],fill="#12325a")
d.text((PAD,26),"#2100421 · 图表解析错误",font=f(34),fill="#ffffff")
d.text((W-260,40),"2026-12-14",font=f(22),fill="#bcd4f0")
y=HDR+34
fB=f(20); fT=f(23)
for k,v in rows:
    if k=="T":
        d.text((PAD+14,y),v,font=fT,fill="#5a4a2a"); y+=36
    elif k=="_":
        d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=29
    else:
        lab="修前 ×" if k=="X" else "修后 √"
        d.text((PAD+10,y),lab,font=f(21),fill=("#b3261e" if k=="X" else "#1a7f37"))
        d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=29
y+=16
d.rounded_rectangle([PAD,y,W-PAD,y+96],12,fill="#f5f1e6",outline="#d8cfae")
d.text((PAD+20,y+12),"要点：docx 卷的表格数据格若含 WMF 公式，整行会被抽掉，只剩表头残留「| 单件利润／元 | 销量／件」",font=f(21),fill="#7a4a00")
d.text((PAD+20,y+50),"全库 markdown 分隔行残留 10 题（已查，均嵌在行内，非独立行，暂不处理）",font=f(19),fill="#7a4a00")
y+=120
im.crop((0,0,W,y+PAD)).save(r"E:\jin\netclass\data\export\图表解析_2100421_20261214.png")
print("saved",(W,y+PAD))

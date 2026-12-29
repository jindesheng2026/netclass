from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s): return ImageFont.truetype(F,s)
W=1560; PAD=46
rows=[
 ("T","沪教五四制七上·12.2.4 分组分解法 第54题（热门定理）"),
 ("X","stem 只有 19 个字：「请看下面的问题：把 x⁴+4 分解因式」"),
 ("_","      真正的题目本体（苏菲·热门的添项法 + 三个小问）全被塞进了 analysis 尾部"),
 ("_","      analysis 里还混着错字「x4+16x²+82」，应是 64"),
 ("V","stem 补全为 316 字：保留「分析」段（配 4x² → (x²+2)²-(2x)² → 两式相乘），"),
 ("_","再接「请你依照苏菲·热门的做法，将下列各式因式分解（1）x^4+64（2）x^4+4y^4"),
 ("_","（3）x^2-2ax-b^2+2ab」"),
 ("_","analysis 重写：配 16x^2 → (x²+8)²-(4x)² → (x²+4x+8)(x²-4x+8)，展开验算=x⁴+64 √"),
]
HDR=96
im=Image.new("RGB",(W,1200),"#ffffff"); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,HDR],fill="#12325a")
d.text((PAD,26),"#1846806 · 题干被解析吞掉",font=f(34),fill="#ffffff")
d.text((W-260,40),"2026-12-14",font=f(22),fill="#bcd4f0")
y=HDR+34
fB=f(21); fT=f(24)
for k,v in rows:
    if k=="T":
        d.text((PAD+14,y),v,font=fT,fill="#5a4a2a"); y+=36
    elif k=="_":
        d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=30
    else:
        col="#b3261e" if k=="X" else "#1a7f37"
        lab="修前 ×" if k=="X" else "修后 √"
        d.text((PAD+10,y),lab,font=f(23),fill=col)
        d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=30
y+=16
d.rounded_rectangle([PAD,y,W-PAD,y+100],12,fill="#f5f1e6",outline="#d8cfae")
d.text((PAD+20,y+14),"全库同类：stem<40 且 analysis>250 共 8,911 题；尾部含题干指令句的粗筛 430 题",font=f(23),fill="#7a4a00")
d.text((PAD+20,y+54),"清单：data\\export\\题干被解析吞掉_20261214.json（粗筛，需按卷核）",font=f(19),fill="#7a4a00")
y+=124
im.crop((0,0,W,y+PAD)).save(r"E:\jin\netclass\data\export\题干被吞_1846806_20261214.png")
print("saved",(W,y+PAD))


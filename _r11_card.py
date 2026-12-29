from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s): return ImageFont.truetype(F,s)
W=1560; PAD=46
cards=[
("#1869726",[
 ("题","���教七下·1.1.4 单项式的乘法 第7题（新定义）"),
 ("修前 ×","stem: 如果 表示-4xyz， 表示2abcd，求 ×【IMG:…p732574_x2_4_390.png】的值"),
 ("     ","      三张定义图全丢，只剩一张乘号图占位；answer 指数平写 -16m4n³"),
 ("修后 √","如果三角形（顶点标 x，底边两端标 y、z）表示 -4xyz，方框（上排 a、c，下排 b、d）"),
 ("     ","表示 2a^b c^d，求三角形（顶点 m，底边两端 n、2）与方框（上排 n、m，下排 2、3）的乘积"),
 ("     ","answer: -16m^4n^3   analysis 按定义法则重写"),
]),
("#2148276",[
 ("题","七下期中易错题 第14题（列方程）"),
 ("修前 ×","stem 尾部残留 '𝑥+120 𝑥 𝑥 𝑥'；options: ['− = 3','− = 3 50 50+6 …']；analysis 空"),
 ("修后 √","options: ['(x+120)/50 - x/(50+6) = 3','x/50 - x/(50+6) = 3',"),
 ("     ","'x/50 - (x+120)/(50+6) = 3','(x+120)/(50+6) - x/50 = 3']"),
 ("     ","answer: C   analysis: 计划 x/50 天、实际 (x+120)/56 天，提前 3 天 → C"),
]),
("#2089310",[
 ("题","华师七下·寒假预习第05讲 第5题（二元一次方程定义）"),
 ("修前 ×","stem: 若 是关于x，y的二元一次方程，则（）   ← 方程全丢"),
 ("     ","answer: '，'（答案是一个逗号）  options: 四项全是 IMG 图堆  analysis: 只剩标点"),
 ("修后 √","若 (m-2023)x^(|m|-2023) + (n+4)y^(|n|-3) = 2023 是关于 x，y 的二元一次方程，则（）"),
 ("     ","A. m=±2024，n=±4   B. m=-2024，n=±4   C. m=±2024，n=4   D. m=-2024，n=4"),
 ("     ","answer: C（|m|=2024 且 m≠2023；|n|=4 且 n≠-4）"),
]),
]
# 预排版
lines=[]
for t,rows in cards:
    lines.append(("H",t)); lines.append(("S",""))
    for k,v in rows: lines.append((k,v))
    lines.append(("S",""))
im=Image.new("RGB",(W,10),"#ffffff"); d=ImageDraw.Draw(im)
y=PAD
# 页头
HDR=96
im2=Image.new("RGB",(W,4000),"#ffffff"); d=ImageDraw.Draw(im2)
d.rectangle([0,0,W,HDR],fill="#12325a")
d.text((PAD,26),"解析错误 三题 · 原卷核对与修复（2026-12-14）",font=f(34),fill="#ffffff")
d.text((W-330,40),"#1869726 / #2148276 / #2089310",font=f(22),fill="#bcd4f0")
y=HDR+34
fB=f(22); fK=f(23)
for k,v in lines:
    if k=="H":
        d.rectangle([PAD,y,W-PAD,y+46],fill="#e8effa")
        d.text((PAD+16,y+10),v,font=f(26),fill="#12325a"); y+=46+18
    elif k=="S": y+=6
    else:
        col="#12325a"
        if k=="修前 ×": col="#b3261e"
        if k=="修后 √": col="#1a7f37"
        d.text((PAD+10,y),k,font=fK,fill=col)
        for i,seg in enumerate(v.split("\n")):
            d.text((PAD+130,y+i*30),seg,font=fB,fill="#333333")
        y+=30*len(v.split("\n"))+8
# KPI
y+=16
d.rounded_rectangle([PAD,y,W-PAD,y+96],12,fill="#f5f1e6",outline="#d8cfae")
d.text((PAD+20,y+14),"全库同类：answer 只剩符号（无数字/字母/汉字/圈号）  3,627 题",font=f(24),fill="#7a4a00")
d.text((PAD+20,y+52),"其中 fill 2,264 / solve 1,363；TOP：'．'1,065 '，'299 '；'166 '<'147 '/'141",font=f(20),fill="#7a4a00")
y+=120
im=im2.crop((0,0,W,y+PAD))
im.save(r"E:\jin\netclass\data\export\解析错误_三题_20261214.png")
print("saved",im.size)

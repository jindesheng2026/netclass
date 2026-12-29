from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s): return ImageFont.truetype(F,s)
W=1560; PAD=46
XJ="\u6e58\u6559\u7248\u4e03\u4e0b"
cards=[
("#1869726",[
 ("T",XJ+"·1.1.4 单项式的乘法 第7题（新定义）"),
 ("X","stem: 如果 表示-4xyz， 表示 2a^b c^d，求 ×【IMG:…x2_4_390.png】的值"),
 ("_","      三张定义图（三角形/方框/待求式子）全丢，只剩一张乘号图占位"),
 ("_","      answer 指数平写 -16m4n³，并且 × 后面本该是两张式子图"),
 ("V","如果三角形（顶点标 x，底边两端标 y、z）表示 -4xyz，方框（上排 a、c，下排 b、d）"),
 ("_","表示 2a^b c^d，求三角形（顶点 m，底边两端 n、2）与方框（上排 n、m，下排 2、3）"),
 ("_","的乘积的值．  answer: -16m^4n^3  analysis 按定义法则重写并补指数"),
]),
("#2148276",[
 ("T","七下期中易错题 第14题（由实际问题抽象方程）"),
 ("X","stem 尾部残留 'x+120 x x x'（分式被拍平后丢在句尾）"),
 ("_","      options: ['− = 3','− = 3 50 50+6 50 50+6 …'] —— 分式上下结构全乱"),
 ("_","      analysis 为空"),
 ("V","options: ['(x+120)/50 - x/(50+6) = 3','x/50 - x/(50+6) = 3',"),
 ("_","'x/50 - (x+120)/(50+6) = 3','(x+120)/(50+6) - x/50 = 3']"),
 ("_","answer: C   analysis 计划 x/50 天、实际 (x+120)/56 天，提前 3 天 → C"),
]),
("#2089310",[
 ("T","华师七下·寒假预习第05讲 第5题（二元一次方程定义）"),
 ("X","stem: 若 是关于x，y的二元一次方程，则（）   ← 方程整段是图片，全丢"),
 ("_","answer: '，'（答案就是一个逗号）"),
 ("_","options: 四项全是 IMG 图堆（11 张碎片图）  analysis: 只剩标点"),
 ("V","若 (m-2023)x^(|m|-2023) + (n+4)y^(|n|-3) = 2023 是关于 x，y 的二"),
 ("_","元一次方程，则（）"),
 ("_","A. m=±2024，n=±4   B. m=-2024，n=±4   C. m=±2024，n=4   D. m=-2024，n=4"),
 ("_","answer: C（|m|=2024 且 m≠2023 → m=±2024；|n|=4 且 n≠-4 → n=4）"),
]),
]
HDR=96
im=Image.new("RGB",(W,4000),"#ffffff"); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,HDR],fill="#12325a")
d.text((PAD,26),"解析错误 三题 · 原卷核对与修复（2026-12-14）",font=f(34),fill="#ffffff")
y=HDR+34
fB=f(21); fT=f(24)
for t,rows in cards:
    d.rectangle([PAD,y,W-PAD,y+46],fill="#e8effa")
    d.text((PAD+16,y+10),t,font=f(26),fill="#12325a"); y+=46+10
    for k,v in rows:
        if k=="T":
            d.text((PAD+14,y),v,font=fT,fill="#5a4a2a"); y+=34
        elif k=="_":
            d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=30
        else:
            col="#b3261e" if k=="X" else "#1a7f37"
            lab="修前 ×" if k=="X" else "修后 √"
            d.text((PAD+10,y),lab,font=f(23),fill=col)
            d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=30
        y+=0
    y+=14
y+=10
d.rounded_rectangle([PAD,y,W-PAD,y+100],12,fill="#f5f1e6",outline="#d8cfae")
d.text((PAD+20,y+14),"全库同类：answer 只剩符号（无数字/字母/汉字/圈号、非判断题）3,627 题",font=f(24),fill="#7a4a00")
d.text((PAD+20,y+54),"fill 2,264 / solve 1,363；TOP '．'1,065  '，'299  '；'166  '<'147  '/'141",font=f(20),fill="#7a4a00")
y+=124
im.crop((0,0,W,y+PAD)).save(r"E:\jin\netclass\data\export\解析错误_三题_20261214.png")
print("saved",(W,y+PAD))

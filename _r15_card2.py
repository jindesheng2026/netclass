from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s): return ImageFont.truetype(F,s)
W=1560; PAD=46
im=Image.new("RGB",(W,900),"#ffffff"); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,96],fill="#7a1f1f")
d.text((PAD,26),"为什么修了几十次还在出现 · 根因诊断",font=f(34),fill="#ffffff")
d.text((W-300,40),"2026-12-14",font=f(22),fill="#f0c8c8")
y=130
d.text((PAD,y),"一、实测证据（#2100421 这一题）",font=f(25),fill="#7a1f1f"); y+=42
for t in ["抽取层 extract_docx 输出：表头 + 第1/2/3单 共 4 行，完整",
          "切题层 parse_lines 输出：同样 4 行，完整，一张图没少",
          "库内 stem：只剩表头 1 行，第1/2/3单三行全无"]:
    d.text((PAD+16,y),"· "+t,font=f(20),fill="#333333"); y+=32
d.text((PAD+16,y),"→ 缺陷不在现在的引擎，是某个历史版本造成的，之后这卷从未被重解析",font=f(20),fill="#b3261e"); y+=46

d.text((PAD,y),"二、全库一致性实测（随机 20 卷，初中数学 docx）",font=f(25),fill="#7a1f1f"); y+=42
for t in ["对齐 328 题，其中 250 题与当前引擎重解析结果不同 —— 76.2%",
          "13/20 卷有差异；另有 5 卷库里连题号都对不上（src_seq 缺失）",
          "库内 70 万题，按这个比例，绝大多数仍是旧引擎产物，从未同步"]:
    d.text((PAD+16,y),"· "+t,font=f(20),fill="#333333"); y+=32
y+=20

d.text((PAD,y),"三、为什么会这样",font=f(25),fill="#7a1f1f"); y+=42
for t in ["修的粒度是「一道题的四个字段」，引擎却在持续变 —— 修题不修引擎，问题会不断再生",
          "判据全靠正则猜，每加一条就误伤一片（单字母 914 假阳性、表头 6396→22、上标 16 万误报）",
          "没有回归集：每次改判据只能抽看几条，没有 Golden 集自动比对，修 A 必伤 B",
          "几十个批量脚本先后改同一个 stem，彼此判据冲突，库内没有单一真相源"]:
    d.text((PAD+16,y),"· "+t,font=f(20),fill="#333333"); y+=32
y+=20
d.rounded_rectangle([PAD,y,W-PAD,y+86],12,fill="#f5f1e6",outline="#d8cfae")
d.text((PAD+20,y+14),"结论：不是「修不完」，是没有版本化与一致性校验 —— 修的是症状，没治的是机制",font=f(22),fill="#7a4a00")
d.text((PAD+20,y+50),"要让同类缺陷停止再生，必须先把这三件事补上（下一段给出）",font=f(19),fill="#7a4a00")
y+=110
im.crop((0,0,W,y+PAD)).save(r"E:\jin\netclass\data\export\根因诊断_为什么修不完_20261214.png")
print("saved",(W,y+PAD))


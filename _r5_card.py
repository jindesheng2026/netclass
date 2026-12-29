# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
W, H = 1440, 900
BG, INK, SUB, WARN, OK, ACC = (250, 250, 247), (28, 30, 36), (108, 114, 126), (190, 84, 40), (22, 120, 90), (28, 106, 200)
img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
t42, t26, t20, t46, t17 = F(42), F(26), F(20), F(46), F(17)

d.rectangle([0, 0, W, 122], fill=(24, 40, 72))
d.text((52, 30), "图表题修复 · #1863054", font=t42, fill=(255, 255, 255))
d.text((52, 86), "732267 · 华师七下 5.3 实践与探索（分层练习）· 第5题 · 解答题", font=t17, fill=(190, 202, 225))

K = [("1 题", "已修并写库", OK), ("解析张冠李戴", "串到了另一道分糖题", WARN), ("表格 3×3", "已渲染成真表", OK), ("457", "全库同族候选", ACC)]
x0, y0, bw, bh, gp = 52, 150, 318, 126, 18
for i, (n, lab, col) in enumerate(K):
    x = x0 + i * (bw + gp)
    d.rounded_rectangle([x, y0, x + bw, y0 + bh], 12, fill=(255, 255, 255), outline=(224, 226, 232), width=1)
    d.text((x + 20, y0 + 16), n, font=(t46 if len(n) < 4 else t26), fill=col)
    d.text((x + 20, y0 + 84), lab, font=t17, fill=SUB)

y = 316
d.text((52, y), "表格：原来是一段 tab 分隔的长文本，页面上一排字", font=t26, fill=INK); y += 40
d.text((66, y), "×", font=t20, fill=WARN); d.text((96, y), "甲 乙 / 进价（元/本）  m  m-2 / 售价（元/本）  20  13   ← render_q 出 0 个 table", font=t20, fill=WARN); y += 34
d.text((66, y), "√", font=t20, fill=OK); d.text((96, y), "|  | 甲 | 乙 | / | 进价（元/本） | m | m−2 | / | 售价（元/本） | 20 | 13 |   ← 出 1 个 table、3 行", font=t20, fill=INK); y += 44

d.text((52, y), "解析：整段是别的题的", font=t26, fill=INK); y += 40
d.text((66, y), "×", font=t20, fill=WARN); d.text((96, y), "「解：设有 x 个小朋友，依题意 4(x-1)=3x+7，故选：B」—— 与书刊进价题毫无关系", font=t20, fill=WARN); y += 34
d.text((66, y), "√", font=t20, fill=OK); d.text((96, y), "按原卷 p25–26 重写：400m+300(m−2)=6400 → m=10；", font=t20, fill=INK); y += 30
d.text((96, y), "(20−10)x+(13−8)(800−x)=5750 → x=350，乙 450", font=t20, fill=INK); y += 44

d.rounded_rectangle([52, y + 6, W - 52, y + 150], 12, fill=(255, 246, 238), outline=(232, 202, 176), width=1)
d.text((76, y + 20), "顺带扫出来的同族：解析末句与答案不符 457 题 / 358 卷", font=t26, fill=WARN)
d.text((76, y + 58), "判据：单选题、答案单字母、解析里「故选：X」的最后一个 X 与答案不同 → 两者必有一错（答案抽错，或解析串题）。", font=t20, fill=INK)
d.text((76, y + 90), "本题属于后者。这批没动，先出清单，按卷核过再定谁对谁错。", font=t20, fill=INK)

d.text((52, H - 40), r"E:\jin\netclass  ·  备份 _q1863054_bak  ·  规则 §168.12", font=t17, fill=SUB)
p = r"E:\jin\netclass\data\export\图表题修复_1863054_20261214.png"
img.save(p, optimize=True); print(p, img.size)

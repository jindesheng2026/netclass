# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
W, H = 1480, 1010
BG, INK, SUB, WARN, OK, ACC = (250, 250, 247), (28, 30, 36), (108, 114, 126), (190, 84, 40), (22, 120, 90), (28, 106, 200)
img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
t40, t24, t19, t44, t16 = F(40), F(24), F(19), F(44), F(16)

d.rectangle([0, 0, W, 118], fill=(24, 40, 72))
d.text((50, 26), "五题修复 · 按原卷逐题", font=t40, fill=(255, 255, 255))
d.text((50, 82), "#2108654 出池 · #1644948 · #2126685 · #1872969 · #2134696", font=t16, fill=(190, 202, 225))

K = [("5 题", "全部处置完", OK), ("1 出池", "答案卷残片", WARN), ("3 题", "题干几乎崩溃", WARN), ("706,688", "池内现量", SUB)]
x0, y0, bw, bh, gp = 50, 144, 330, 120, 14
for i, (n, lab, col) in enumerate(K):
    x = x0 + i * (bw + gp)
    d.rounded_rectangle([x, y0, x + bw, y0 + bh], 12, fill=(255, 255, 255), outline=(224, 226, 232), width=1)
    d.text((x + 18, y0 + 14), n, font=(t44 if len(n) < 5 else t24), fill=col)
    d.text((x + 18, y0 + 78), lab, font=t16, fill=SUB)

y = 296
def blk(head, sub, lines):
    global y
    d.text((50, y), head, font=t24, fill=INK)
    d.text((50 + d.textlength(head, font=t24) + 12, y + 4), sub, font=t16, fill=SUB)
    y += 36
    for col, mk, tx in lines:
        d.text((62, y), mk, font=t19, fill=col); d.text((90, y), tx, font=t19, fill=col); y += 30
    y += 14

blk("答案卷切题残片 → 出池", "742092 罗湖七上期中真题卷答案",
    [(WARN, "×", "stem 只剩「−500． 真题 / 试卷」，answer 落到「C ．」，analysis 空"),
     (OK, "√", "同目录 rid742091 真题卷（21 题）在，本题标记出池，不进卷")])

blk("分段定义被拍成嵌套括号", "731279 有理数乘方 docx · 变式7-1",
    [(WARN, "×", "a*b=(a^b(a≤b，a≠0)b^a(a>b，b≠0))    ← 两行定义挤进一对括号"),
     (OK, "√", "当 a≤b 且 a≠0 时 a*b=a^b；当 a>b 且 b≠0 时 a*b=b^a")])

blk("分式全拍平 + 答案错位", "739528 专题05 分式 · 第7题",
    [(WARN, "×", "「已知 = ，求 的值」+ 分行 x² +1 2 x⁴ +1 / x 1 x² +1"),
     (WARN, "×", "answer =「(1) 7 1 (2) 21 (3)1 1 x²」"),
     (OK, "√", "x/(x²+1)=1/2 → (x²+1)/x=2，全式还原成 1/2 型；三小问答案 1/7、1/21、1")])

blk("题干只剩两个角", "732681 第十章三角形 · 第4题",
    [(WARN, "×", "stem =「∠ADC＝90°，∠ADB＝」   正题一个字没进来"),
     (OK, "√", "第一条 3a+b、第二条 2a−b、求 m 范围与周长最大值，答案 49")])

blk("指数丢 + 答案和解析都是邻题的", "741108 合并同类项 · 第6题",
    [(WARN, "×", "2mx3yb 与 ﹣5nx2a﹣3y（指数平写）；answer/analysis 是「2x²+ax﹣y+6…」那题"),
     (OK, "√", "2mx³y^b 与 −5nx^(2a−3)y；answer a=3,b=1；解析补 (7a−22)^(2022)=1")])

d.rounded_rectangle([50, y + 2, W - 50, y + 96], 12, fill=(255, 246, 238), outline=(232, 202, 176), width=1)
d.text((72, y + 16), "这五题的共同点：都不是「改一个字符」，而是切题边界错位 —— 题干、答案、解析来自不同题（或不同页）。", font=t19, fill=INK)
d.text((72, y + 50), "对照原卷能救回来；只靠库内文本自洽检查，救不回来。原因已记进 §168.13。", font=t19, fill=INK)

d.text((50, H - 34), r"E:\jin\netclass  ·  备份 _r6_bak  ·  规则 §168.13", font=t16, fill=SUB)
p = r"E:\jin\netclass\data\export\五题修复_20261214.png"
img.save(p, optimize=True); print(p, img.size)

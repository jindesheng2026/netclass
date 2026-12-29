# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
W, H = 1460, 1330
BG, INK, SUB, ACC, WARN, OK = (250, 250, 247), (28, 30, 36), (108, 114, 126), (28, 106, 200), (190, 84, 40), (22, 120, 90)
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
t42, t26, t20, t46, t17 = F(42), F(26), F(20), F(46), F(17)

d.rectangle([0, 0, W, 122], fill=(24, 40, 72))
d.text((52, 30), "指数（上标）丢失 · 三题", font=t42, fill=(255, 255, 255))
d.text((52, 86), "#2144143 · #2259320 · #2139971   按原卷逐项补上标    2026-12-14", font=t17, fill=(190, 202, 225))

K = [("3 题", "已修并写库", OK), ("163,042", "全库粗口径命中处", WARN), ("不可批量", "判据不可靠", WARN), ("_r4_bak", "备份表", SUB)]
x0, y0, bw, bh, gp = 52, 150, 325, 126, 14
for i, (n, lab, col) in enumerate(K):
    x = x0 + i * (bw + gp)
    d.rounded_rectangle([x, y0, x + bw, y0 + bh], 12, fill=(255, 255, 255), outline=(224, 226, 232), width=1)
    d.text((x + 20, y0 + 16), n, font=t46, fill=col)
    d.text((x + 20, y0 + 82), lab, font=t17, fill=SUB)

y = 316
def blk(head, sub, bad, good):
    global y
    d.text((52, y), head, font=t26, fill=INK)
    d.text((52 + d.textlength(head, font=t26) + 14, y + 4), sub, font=t17, fill=SUB)
    y += 40
    for ln in bad:
        d.text((66, y), "×", font=t20, fill=WARN); d.text((96, y), ln, font=t20, fill=WARN); y += 33
    for ln in good:
        d.text((66, y), "√", font=t20, fill=OK);   d.text((96, y), ln, font=t20, fill=INK); y += 33
    y += 20

blk("选项指数全是平写", "742726 · 光明区7下期末 · 第3题 · 答案 D",
    ["（﹣a）3＝a3    （x﹣y）2＝x2﹣y2",
     "（a2）3＝a3    （b+a）（b﹣a）＝b2﹣a2",
     "分析里 a6 也没上标"],
    ["（﹣a）³＝a³    （x﹣y）²＝x²﹣y²",
     "（a²）³＝a³    （b+a）（b﹣a）＝b²﹣a²",
     "分析 C 项改 a^6；四项错项本身保留原卷印法"])

blk("下标被错当数字，指数平写", "743227 · 整式加减期中复习 · 题型08 第1题 · 答案 C",
    ["3x2y 与3xy2    -2x2y2与-2x",
     "-下标3ab²与4b²a    ← 3 变成了下标字符",
     "3a2 与3b2"],
    ["3x²y 与 3xy²    -2x²y² 与 -2x",
     "-3ab² 与 4b²a    ← 还原为数字 3",
     "3a² 与 3b²；分析同步（同类项 a¹b² 成立）"])

blk("四项指数全平写 + 分析为空", "741595 · 冀教七下模拟卷02 · 第5题 · 答案 B",
    ["a4 ×a3 = a12    (a3)2 = a6",
     "a6 ÷a2 = a3    (-3x)2 = -9x2",
     "analysis 整段是空的"],
    ["a^4·a^3=a^12    (a^3)^2=a^6",
     "a^6÷a^2=a^3    (-3x)²=-9x²",
     "按 p11 补全 A/B/C/D 逐项判定，错项按原卷保留"])

d.rounded_rectangle([52, y + 6, W - 52, y + 168], 12, fill=(255, 246, 238), outline=(232, 202, 176), width=1)
d.text((76, y + 20), "全库同类：量级有了，判据不成立", font=t26, fill=WARN)
d.text((76, y + 58), "粗口径「字母+数字」：163,042 处 / 38,824 题 / 12,114 卷 —— 但里面混着 cm2（面积单位）、", font=t20, fill=INK)
d.text((76, y + 90), "v0（初速下标）、R2（电阻标记）、（1）39（题号括号）。窄口径换成「括号后数字」仍有 22,616 题，", font=t20, fill=INK)
d.text((76, y + 122), "误报照样一堆。结论：上标只能靠抽取层的字号/坐标判，文本层正则无解 —— 三题按卷手改是唯一稳妥路子。", font=t20, fill=INK)

d.text((52, H - 68), "注：图内 ^n 即库中实际存入的 Unicode 上标（msyh 缺 4/6/12 字形，此处以 ^ 代替显示）", font=t17, fill=SUB)
d.text((52, H - 40), r"E:\jin\netclass  ·  备份 _r4_bak  ·  规则 §168.11", font=t17, fill=SUB)
p = r"E:\jin\netclass\data\export\指数丢失_三题_20261214.png"
img.save(p, optimize=True)
print(p, img.size)

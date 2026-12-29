# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
W, H = 1440, 1150
BG, INK, SUB, ACC, WARN, OK = (250, 250, 247), (28, 30, 36), (108, 114, 126), (28, 106, 200), (190, 84, 40), (22, 120, 90)
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
title, h1, body, kpi, small = F(42), F(26), F(20), F(46), F(17)

d.rectangle([0, 0, W, 122], fill=(24, 40, 72))
d.text((52, 30), "三题解析修复", font=title, fill=(255, 255, 255))
d.text((52, 86), "#2227065 · #2229589 · #1874443   全部回原卷重写    2026-12-14", font=small, fill=(190, 202, 225))

KPI = [("3 题", "已修并写库", OK), ("3 类", "不同病症", ACC), ("0", "残留脏字符", OK), ("_r3_bak", "备份表", SUB)]
x0, y0, bw, bh, gap = 52, 150, 318, 126, 18
for i, (n, lab, col) in enumerate(KPI):
    x = x0 + i * (bw + gap)
    d.rounded_rectangle([x, y0, x + bw, y0 + bh], 12, fill=(255, 255, 255), outline=(224, 226, 232), width=1)
    d.text((x + 22, y0 + 18), n, font=kpi, fill=col)
    d.text((x + 22, y0 + 80), lab, font=small, fill=SUB)

y = 316
def block(head, rid, before, after):
    global y
    d.text((52, y), head, font=h1, fill=INK)
    d.text((52 + d.textlength(head, font=h1) + 14, y + 4), rid, font=small, fill=SUB)
    y += 40
    for ln in before:
        d.text((66, y), "×", font=body, fill=WARN)
        d.text((96, y), ln, font=body, fill=WARN)
        y += 34
    for ln in after:
        d.text((66, y), "√", font=body, fill=OK)
        d.text((96, y), ln, font=body, fill=INK)
        y += 34
    y += 22

block("题干被噪声串污染", "rid 743310 ·【沪科】7上期末卷_2 · seq30 · fill",
      ["× （5− 分）为了了 − 解我校七年级 −1020 名学生的数学 − 成绩",
       "analysis 末尾吞进下一题：4 + 3 = 2 + 4"],
      ["为了了解我校七年级 1020 名学生的数学成绩，从中随机抽取了 130 名…",
       "analysis 只留样本容量解释，答案 130 核对通过"])

block("分式方程整体丢失", "rid 743315 ·【沪科】七下必考题型 · seq80 · solve",
      ["已知关于 x 的分式方程 = 2 + 无解                 ← 分子分母全丢",
       "answer 变成「3 − −」"],
      ["已知关于 x 的分式方程 x/(x−3)=2+k/(x−3) 无解",
       "answer = 3；详解补全：去分母 x=2(x−3)+k → x=6−k → k=3"])

block("方程组大括号被拍平", "rid 732715 ·【专题训练】06 · seq45 · solve",
      ["左花括号被拆成 4 个孤立字符，等号前的表达式整体丢失",
       "analysis 两张图：一张全白 147×138，一张整段解析截图 2045×1028（与文字重复）"],
      ["max{9x−1,t}=9x−1，min{4x，12}=4x，恰有三个整数解",
       "analysis 重写为文字式 (t+1)/9<x<3；两张图移除，答案 9 核对通过"])

d.rounded_rectangle([52, y + 4, W - 52, y + 118], 12, fill=(255, 246, 238), outline=(232, 202, 176), width=1)
d.text((76, y + 20), "共性", font=h1, fill=WARN)
d.text((76, y + 58), "三题都不是「单个错字」，而是公式结构（分式 / 方程组大括号 / 括号）在文本层被拍平，", font=body, fill=INK)
d.text((76, y + 88), "再叠加吞题与垃圾字符。这类只能按原卷逐题重写，正则替换会把别的题改坏。", font=body, fill=INK)

d.text((52, H - 42), r"E:\jin\netclass  ·  备份 _r3_bak  ·  规则 §168.10", font=small, fill=SUB)
p = r"E:\jin\netclass\data\export\三题解析修复_20261214.png"
img.save(p, optimize=True)
print(p, img.size)



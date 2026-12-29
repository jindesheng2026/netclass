# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
W, H = 1420, 830
BG, INK, SUB, WARN, OK, ACC = (250, 250, 247), (28, 30, 36), (108, 114, 126), (190, 84, 40), (22, 120, 90), (28, 106, 200)
img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
t40, t24, t19, t44, t16 = F(40), F(24), F(19), F(44), F(16)
d.rectangle([0, 0, W, 116], fill=(24, 40, 72))
d.text((48, 24), "题干尾部混入页眉 · #2148862", font=t40, fill=(255, 255, 255))
d.text((48, 80), "743351 【考点训练】期末真题必刷易错130题 · 第56题 · 答案 A", font=t16, fill=(190, 202, 225))
K = [("1 题", "已修并写库", OK), ("3 张", "全白图已删", WARN), ("4→1", "图标记数", ACC), ("1,512", "全库同类", ACC)]
x0, y0, bw, bh = 48, 142, 320, 112
for i, (n, lab, col) in enumerate(K):
    x = x0 + i * (bw + 16)
    d.rounded_rectangle([x, y0, x + bw, y0 + bh], 12, fill=(255, 255, 255), outline=(224, 226, 232), width=1)
    d.text((x + 18, y0 + 12), n, font=(t44 if len(n) < 5 else t24), fill=col)
    d.text((x + 18, y0 + 74), lab, font=t16, fill=SUB)
y = 282
d.text((48, y), "修前", font=t24, fill=INK); y += 36
for tx in ["…则阴影部分面积为（）【IMG:x11_4_54.png】【IMG:x11_5_558.png】【IMG:x11_6_559.png】",
           "【IMG:x11_7_560.png】  期末真题必刷易错130 题（学生版）   ← 卷名+（学生版）页脚，四张图三张全白"]:
    d.text((60, y), "×", font=t19, fill=WARN); d.text((88, y), tx, font=t19, fill=WARN); y += 30
y += 10
d.text((48, y), "修后", font=t24, fill=INK); y += 36
for tx in ["…平移距离为 6，则阴影部分面积为（　）【IMG:p743351_x11_4_54.png】",
           "页脚去掉；三张 0.00% 非白像素的空图删除，只留 704×357 那张完整图（ABCDOECF 标签齐全）"]:
    d.text((60, y), "√", font=t19, fill=OK); d.text((88, y), tx, font=t19, fill=INK); y += 30
y += 18
d.rounded_rectangle([48, y, W - 48, y + 168], 12, fill=(255, 246, 238), outline=(232, 202, 176), width=1)
d.text((70, y + 14), "全库同类 1,512 题 / 1,025 卷，但机械截断踩了坑", font=t24, fill=WARN)
d.text((70, y + 52), "判据「stem 尾部 52 字内有（学生版）/（解析版）/微信公众号/资料库/第N页」命中 1,512 题。", font=t19, fill=INK)
d.text((70, y + 82), "试跑机械截断：324 题可切，但「（提分卷）（解析版）」这种卷名自带括号的，切点会落进卷名里，", font=t19, fill=INK)
d.text((70, y + 112), "还可能把题干末尾的 R．、（）一起吃。所以只出清单不批量 —— 这类还是按卷扫一遍。", font=t19, fill=INK)
d.text((70, y + 142), "清单：data\\export\\题干页脚截断_20261214.csv", font=t16, fill=SUB)
d.text((48, H - 30), r"E:\jin\netclass  ·  备份 _q2148862_bak  ·  规则 §168.14", font=t16, fill=SUB)
p = r"E:\jin\netclass\data\export\题干页脚_2148862_20261214.png"
img.save(p, optimize=True); print(p, img.size)

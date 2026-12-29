# -*- coding: utf-8 -*-
"""D420 交付卡"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1180, 770
img = Image.new("RGB", (W, H), "#0f1720")
d = ImageDraw.Draw(img)
F = lambda s, b=False: ImageFont.truetype(r"C:\Windows\Fonts\%s" % ("msyhbd.ttc" if b else "msyh.ttc"), s)
d.rectangle([0, 0, W, 10], fill="#38bdf8")
d.text((48, 44), "D420  题干水印文字清零 + 答案只剩符号分流", font=F(40, True), fill="#e6edf3")
d.text((48, 104), "2026-12-15 ｜ 引擎 21d5c47a622d 未改动 ｜ Golden 10/10 ｜ 基线 34,855 卷 0 变化", font=F(22), fill="#8b98a5")

rows = [
    ("题干页眉页脚（网址/站点名/页码标记/残码）", "666 题", "#22c55e"),
    ("  其中第一批（http/www/教育网…）", "604 题", "#22c55e"),
    ("  其中第二批（2-1-c-n-j-y 等站标残码）", "62 题", "#22c55e"),
    ("解析字段 analysis 水印", "127 题", "#22c55e"),
    ("题干残留（改后复查）", "0 行", "#38bdf8"),
    ("答案只剩符号 全量候选", "11,092 条", "#94a3b8"),
    ("  含图 → 图就是答案，不动", "8,682 条", "#94a3b8"),
    ("  纯运算符 <> = + - √ → 真答案，不动", "824 条", "#94a3b8"),
    ("  纯标点/占位 ， ； / . ## → 清空+待补", "1,595 条", "#f59e0b"),
    ("选项 options 水印（会挪 A/B/C/D 位次，只出清单）", "78 条", "#f59e0b"),
]
y = 160
for label, val, col in rows:
    d.text((60, y), label, font=F(24), fill="#c9d4de")
    w = d.textlength(val, font=F(24, True))
    d.text((W - 60 - w, y), val, font=F(24, True), fill=col)
    y += 46
    d.line([60, y - 10, W - 60, y - 10], fill="#1e2a36")

d.text((60, y + 8), "备份：_d420_head_bak(666) / _d420_ana_bak(127) / _d420_sym_bak(1,595)", font=F(21), fill="#8b98a5")
d.text((60, y + 44), "台账：题干页眉页脚 / 解析字段水印 / 答案只剩符号 / 选项水印待核（均 20261215）", font=F(21), fill="#8b98a5")
d.text((60, y + 80), "结论：题干不留站标文字，答案不留空壳；运算符单符号是真答案，未误伤", font=F(21, True), fill="#38bdf8")
img.save(r"E:\jin\netclass\data\export\D420_水印文字与符号答案_20261215.png")
print("ok")


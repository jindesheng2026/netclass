# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

W, H = 1180, 720
img = Image.new("RGB", (W, H), "#0f1720")
d = ImageDraw.Draw(img)
F = lambda s, b=False: ImageFont.truetype(r"C:\Windows\Fonts\%s" % ("msyhbd.ttc" if b else "msyh.ttc"), s)
d.rectangle([0, 0, W, 10], fill="#34d399")
d.text((48, 40), "D422  题干整段是解析/标答 → 切开或出池", font=F(37, True), fill="#e6edf3")
d.text((48, 98), "2026-12-15 ｜ 引擎 21d5c47a622d ｜ Golden 10/10 ｜ 基线 34,855 卷 0 变化", font=F(21), fill="#8b98a5")

rows = [
    ("题干里带【解答】【分析】【详解】【标答】等标记", "809 题", "#94a3b8"),
    ("  标记前还有真题干 → 截断 + 回填", "30 题", "#22c55e"),
    ("    其中回填答案（answer 空 → 用【标答】）", "27 题", "#22c55e"),
    ("    其中回填解析（analysis 空 → 用【解析】）", "2 题", "#22c55e"),
    ("  题干一开头就是解析（救不了）→ 出池", "779 题", "#f59e0b"),
    ("    源文件本身是答案/解析卷，无真题干", "454 题", "#8b98a5"),
    ("    源是真题卷、题干字段抓错（可重抽）", "325 题", "#f59e0b"),
    ("另一扫描：题干<40 且 解析>250", "13,506 题 → 正常，不处置", "#8b98a5"),
]
y = 148
for label, val, col in rows:
    d.text((60, y), label, font=F(23), fill="#c9d4de")
    w = d.textlength(val, font=F(23, True))
    d.text((W - 60 - w, y), val, font=F(23, True), fill=col)
    y += 50
    d.line([60, y - 12, W - 60, y - 12], fill="#1e2a36")

d.text((60, y + 6), "只切「标记前有真题干」的；题干就是解析的一律 pickable=0，别让解法上卷面", font=F(20), fill="#8b98a5")
d.text((60, y + 40), "备份：_d422_stem_bak(30) / _d422_dead_bak(779)   台账：题干被解析占用_*.json", font=F(20), fill="#8b98a5")
d.text((60, y + 74), "结论：27 题白捡答案；779 题出池，325 题已列可重抽清单", font=F(20, True), fill="#34d399")
img.save(r"E:\jin\netclass\data\export\D422_题干是解析_20261215.png")
print("ok")

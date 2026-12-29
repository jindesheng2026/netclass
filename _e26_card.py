# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

W, H = 1180, 700
img = Image.new("RGB", (W, H), "#0f1720")
d = ImageDraw.Draw(img)
F = lambda s, b=False: ImageFont.truetype(r"C:\Windows\Fonts\%s" % ("msyhbd.ttc" if b else "msyh.ttc"), s)
d.rectangle([0, 0, W, 10], fill="#a78bfa")
d.text((48, 40), "D421  「故选 X」与答案字母不符 全库对账", font=F(38, True), fill="#e6edf3")
d.text((48, 98), "2026-12-15 ｜ 引擎 21d5c47a622d ｜ Golden 10/10 ｜ 基线 34,855 卷 0 变化", font=F(21), fill="#8b98a5")

rows = [
    ("解析里带「故选X」的选择题", "166,241 题", "#94a3b8"),
    ("  答案字母与故选一致", "152,398 题", "#22c55e"),
    ("  解析里有多个不同故选 → 跳过", "4,054 题", "#94a3b8"),
    ("  字母不符（含材料题/多字母答案）", "5,543 题", "#8b98a5"),
    ("严格矛盾（非材料题·单字母答案）", "417 题 / 353 卷", "#f59e0b"),
    ("  解析有正误证据 → 改写答案", "14 题", "#22c55e"),
    ("  无证据 → 打待核标记 txt_bad", "403 题", "#f59e0b"),
    ("  涉及卷里 299 卷只 1 题不符 → 不是整卷错位", "不整卷回写", "#8b98a5"),
]
y = 150
for label, val, col in rows:
    d.text((60, y), label, font=F(23), fill="#c9d4de")
    w = d.textlength(val, font=F(23, True))
    d.text((W - 60 - w, y), val, font=F(23, True), fill=col)
    y += 50
    d.line([60, y - 12, W - 60, y - 12], fill="#1e2a36")

d.text((60, y + 6), "判据：①故选字母被明确肯定 ②旧答案字母被明确否掉 ③无第二个字母判正确 ④故选字母未被判错", font=F(20), fill="#8b98a5")
d.text((60, y + 40), "备份：_d421_fix_bak(14) / _d421_queue_bak(403)   台账：故选不符台账_*.json", font=F(20), fill="#8b98a5")
d.text((60, y + 74), "结论：不按「故选」整类回写；只改四条件全中的，其余进 /qc/review 待原卷核", font=F(20, True), fill="#a78bfa")
img.save(r"E:\jin\netclass\data\export\D421_故选不符对账_20261215.png")
print("ok")

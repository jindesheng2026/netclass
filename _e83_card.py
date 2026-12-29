# -*- coding: utf-8 -*-
"""D437 交付卡 PNG"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1180, 800
BG = (250, 250, 252)
INK = (32, 36, 44)
GREY = (110, 118, 130)
ACC = (196, 62, 62)
ACC2 = (36, 92, 168)
GREEN = (30, 122, 74)
AMBER = (150, 96, 30)
F = r"C:\Windows\Fonts\msyh.ttc"
FB = r"C:\Windows\Fonts\msyhbd.ttc"
f_title = ImageFont.truetype(FB, 38)
f_sub = ImageFont.truetype(F, 20)
f_h = ImageFont.truetype(FB, 24)
f_s = ImageFont.truetype(F, 17)
f_sb = ImageFont.truetype(FB, 17)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 92], fill=(24, 28, 36))
d.text((40, 18), u'D437 图太小：#1736492 与全库同类小插图', font=f_title, fill=(255, 255, 255))
d.text((40, 60), u'E:\\jin\\netclass　2026-12-15　只改上屏宽度，不改库、不动源图', font=f_sub,
       fill=(186, 192, 202))


def panel(x, y, w, h, title, color):
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(255, 255, 255), outline=(226, 230, 236))
    d.rectangle([x, y, x + 6, y + h], fill=color)
    d.text((x + 22, y + 14), title, font=f_h, fill=color)
    return y + 54


def wrap(text, x, y, w, font, fill, lh=24):
    line = u''
    for ch in text:
        if d.textlength(line + ch, font=font) > w:
            d.text((x, y), line, font=font, fill=fill)
            y += lh
            line = ch
        else:
            line += ch
    if line:
        d.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


# 左：报题 + 对比
y = panel(32, 108, 470, 486, u'你报的题 #1736492', ACC)
d.text((54, y), u'卷：18-平行四边形的判定-专题训练.docx（九年级·数学）', font=f_s, fill=GREY)
y += 30
d.text((54, y), u'题干：…已知，如图，四边形ABCD，AC，BD交于点O，…', font=f_s, fill=INK)
y += 26
d.text((54, y), u'图：p735387_012.png　184×72（docx 里就贴得小）', font=f_s, fill=INK)
y += 34

d.text((54, y), u'修复前（上屏 22px 高 / 57px 宽）', font=f_sb, fill=ACC)
y += 26
src = Image.open(r"E:\jin\netclass\data\media\735387\p735387_012.png").convert('RGB')
old = src.resize((57, 22), Image.LANCZOS)
d.rounded_rectangle([54, y, 466, y + 36], 6, fill=(255, 255, 255), outline=(226, 230, 236))
img.paste(old, (62, y + 7))
y += 46

d.text((54, y), u'修复后（上屏 360px 宽 / 141px 高）', font=f_sb, fill=GREEN)
y += 26
new = src.resize((360, 141), Image.LANCZOS)
d.rounded_rectangle([54, y, 466, y + 156], 6, fill=(255, 255, 255), outline=(226, 230, 236))
img.paste(new, (62, y + 7))
y += 160
y = wrap(u'同一张位图，只把上屏宽度从 1.5em≈22px 放宽到 2 倍宽（下限 240、上限 360）',
         54, y, 400, ImageFont.truetype(F, 15), GREY, 22)

# 中：全库
y = panel(524, 108, 320, 526, u'全库同类（在池）', ACC2)
rows = [
    (u'如图题', u'332,989', u'在池 181,957'),
    (u'其中图 ≤3 张', u'152,682', u'题'),
    (u'小图 110~340px', u'19,291', u'条 / 16,944 题'),
    (u'题干独占一行', u'12,211', u'条 / 12,057 题'),
    (u'本档生效', u'10,770', u'条 / 10,673 题'),
    (u'其中放大', u'10,740', u'条'),
    (u'原显示宽 <240px', u'6,272', u'条（真被压小）'),
]
for name, n, act in rows:
    d.text((546, y), name, font=f_s, fill=INK)
    d.text((734, y - 1), n, font=ImageFont.truetype(FB, 18), fill=ACC2)
    d.text((546, y + 22), act, font=ImageFont.truetype(F, 14), fill=GREY)
    y += 54

y += 6
d.line([546, y, 820, y], fill=(226, 230, 236))
y += 14
d.text((546, y), u'未生效 1,441', font=f_sb, fill=GREY)
y = wrap(u'彩底徽标 581 ｜ 墨迹不满 736 ｜ 前档接管 124', 546, y + 26, 276, f_s, GREY, 24)

# 右：判据
y = panel(864, 108, 284, 650, u'判据与护栏', AMBER)
steps = [
    (u'认',
     u'题干含「如图」+ 图数 ≤3 + 图独占一行 + 不是公式对象 + 110~340×50~130 + 墨迹行占比 ≥0.75 + 彩色占比 <0.2'),
    (u'给',
     u'宽度 = min(360, max(240, 2 倍原宽))，display:block 单独成行'),
    (u'拦①',
     u'彩底徽标：「题型」「压轴题型」「曾老师数学」这类 sat≥0.2，放大就成假图（581 条）'),
    (u'拦②',
     u'墨迹不满 0.75 的留着不动：多半是公式条/窄横条，放大就破版（736 条）'),
    (u'拦③',
     u'只认题干：解析里的图多为公式碎片，options 走选项档，都不进这一档'),
    (u'验',
     u'/q/1736492 已出 360px；老案例 #13577 #1254155 #1260369 #1295224 #1737078 全未变'),
]
for tag, t in steps:
    d.text((884, y + 1), tag, font=f_sb, fill=AMBER)
    y = wrap(t, 930, y, 192, f_s, GREY, 22) + 14

d.text((40, H - 30), u'名单：_d437_plan2.json（12,211）｜生效明细 _d437_apply.jsonl ｜ 脚本 _e73~_e82',
       font=ImageFont.truetype(F, 15), fill=GREY)
out = r"E:\jin\netclass\data\export\D437_图太小_2026-12-15.png"
img.save(out)
print(out)



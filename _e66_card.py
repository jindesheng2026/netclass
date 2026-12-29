# -*- coding: utf-8 -*-
"""D436 交付卡 PNG（v2，修排版）"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1180, 980
BG = (250, 250, 252)
INK = (32, 36, 44)
GREY = (110, 118, 130)
ACC = (196, 62, 62)
ACC2 = (36, 92, 168)
GREEN = (30, 122, 74)
F = r"C:\Windows\Fonts\msyh.ttc"
FB = r"C:\Windows\Fonts\msyhbd.ttc"
f_title = ImageFont.truetype(FB, 40)
f_sub = ImageFont.truetype(F, 21)
f_h = ImageFont.truetype(FB, 25)
f_s = ImageFont.truetype(F, 18)
f_sb = ImageFont.truetype(FB, 18)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 96], fill=(24, 28, 36))
d.text((40, 20), u'D436 解析错误五题：PDF 公式/上下标层残缺', font=f_title, fill=(255, 255, 255))
d.text((40, 64), u'E:\\jin\\netclass　2026-12-15　引擎 21d5c47a622d（未变）', font=f_sub, fill=(186, 192, 202))


def panel(x, y, w, h, title, color):
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(255, 255, 255), outline=(226, 230, 236))
    d.rectangle([x, y, x + 6, y + h], fill=color)
    d.text((x + 22, y + 16), title, font=f_h, fill=color)
    return y + 60


def wrap(text, x, y, w, font, fill, lh=26):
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


# 左栏：报题
y0 = panel(32, 118, 470, 478, u'你报的 5 题', ACC)
items = [
    (u'#1912283', u'公式层整段缺失：设 是…方程 的…则 的值为', u'出池', ACC),
    (u'#1931523', u'上下标炸行：y = (k<0) … x 1 2，选项尾挂 1 2', u'出池', ACC),
    (u'#1912894', u'炸行，且答案字段抽成公式字母 b c', u'出池', ACC),
    (u'#1913027', u'易错点点评句冒充题干：…直接保留错解。', u'出池', ACC),
    (u'#1918715', u'x1，x² 下标 2 被抽成上标 2，2x x1 2 断行', u'修后出池', GREEN),
]
for qid, desc, tag, col in items:
    d.text((54, y0), qid, font=ImageFont.truetype(FB, 20), fill=INK)
    y = wrap(desc, 160, y0 - 2, 222, f_s, GREY, 24)
    tw = d.textlength(tag, font=f_sb)
    d.text((420 + (64 - tw), y0), tag, font=f_sb, fill=col)
    y0 = max(y, y0 + 26) + 30

# 左栏下：入库防线
panel(32, 618, 470, 300, u'入库防线 Q23 stem_garbled', ACC2)
yy = 618 + 60
for t in [u'相邻序号对（x1，x²）→ 当场改回数字（sev0 带 patch）',
          u'虚词洞 / 炸行 / 易错点条目 → sev1 整题拦，不进组卷池',
          u'限数学卷、限字母 x y a b m n p q k',
          u'物理的 v1 与 v² 是真平方，绝不能动']:
    yy = wrap(u'· ' + t, 58, yy, 420, f_s, GREY, 26) + 8

# 中栏：全库扫描
y1 = panel(524, 118, 310, 478, u'全库同类（在池）', ACC2)
rows = [
    (u'虚词洞（公式缺失）', u'83', u'出池'),
    (u'上下标炸行', u'120', u'出池'),
    (u'易错点条目', u'33', u'出池'),
    (u'序号抽成上标', u'547', u'修 541'),
    (u'答案碎片', u'2', u'重叠'),
]
for name, n, act in rows:
    d.text((546, y1), name, font=f_s, fill=INK)
    d.text((716, y1 - 2), n, font=ImageFont.truetype(FB, 20), fill=ACC)
    d.text((768, y1), act, font=f_s, fill=GREY)
    y1 += 44
y1 += 8
d.line([546, y1, 812, y1], fill=(226, 230, 236))
y1 += 16
d.text((546, y1), u'出池合计', font=f_s, fill=GREY)
d.text((700, y1 - 6), u'243', font=ImageFont.truetype(FB, 26), fill=ACC)
y1 += 44
d.text((546, y1), u'修回数字', font=f_s, fill=GREY)
d.text((700, y1 - 6), u'541', font=ImageFont.truetype(FB, 26), fill=GREEN)

# 中栏下：验收
panel(524, 618, 310, 300, u'验收', GREEN)
yy = 618 + 60
for k, v in [(u'池量', u'664,272 (−243)'), (u'manual_block', u'184,887'),
             (u'Golden 真值', u'10 / 10'), (u'基线', u'34,699 卷 0 变化'), (u'引擎', u'未变')]:
    d.text((546, yy), k, font=f_s, fill=GREY)
    d.text((686, yy), v, font=ImageFont.truetype(FB, 17), fill=INK)
    yy += 44

# 右栏：判据校准
panel(852, 118, 296, 800, u'判据校准：四次误判', (150, 96, 30))
texts = [
    (u'① 无数字无字母当公式洞', u'命中 4,515，抽样全是英语/翻译填空题，废弃'),
    (u'② 必须/防止/导致当错因词', u'命中 2,179，全是物理政治语文真题；改为按卷名限「（易错题）」系列'),
    (u'③ 没排除括号', u'判断题「比例尺表示的是一个比。（）」被误杀'),
    (u'④ 序号对不限学科', u'物理 v1 与 v² 会被改坏；限数学卷后全部为真缺陷'),
]
yy = 118 + 60
for h, t in texts:
    yy = wrap(h, 872, yy, 256, ImageFont.truetype(FB, 19), INK, 25) + 2
    yy = wrap(t, 872, yy, 256, f_s, GREY, 24) + 20

d.text((40, H - 34), u'备份：_d436_bak 237 ｜ _d436_r_bak 541 ｜ 名单 _d436_plan.json / _d436_fix5.json',
       font=f_s, fill=GREY)
out = r"E:\jin\netclass\data\export\D436_解析错误_2026-12-15.png"
img.save(out)
print(out)

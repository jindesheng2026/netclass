# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

W, H = 1240, 600
BG = (247, 248, 250)
CARD = (255, 255, 255)
INK = (32, 36, 44)
SUB = (108, 116, 128)
ACC = (37, 99, 235)
RED = (200, 60, 60)
GRN = (24, 140, 90)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)


def F(sz, bold=False):
    p = r'C:\Windows\Fonts\msyhbd.ttc' if bold else r'C:\Windows\Fonts\msyh.ttc'
    return ImageFont.truetype(p, sz)


f_title = F(30, True)
f_h = F(19, True)
f_b = F(15)
f_s = F(13)

d.text((40, 26), u'D440 答案版行被当题干：尾部残片与断句', font=f_title, fill=INK)
d.text((40, 68), u'报错 #1700868 #1752126 · 定 A/B 两族 · 补空位 · 池量不变 · Golden 10/10', font=f_s, fill=SUB)

for x, w in ((40, 370), (430, 370), (830, 370)):
    d.rounded_rectangle([x, 100, x + w, 560], radius=12, fill=CARD, outline=(226, 230, 236))

# 左：报题前后
x0, y0 = 56, 118
d.text((x0, y0), u'① 报题与修复前后', font=f_h, fill=ACC)
d.text((x0, y0 + 34), u'#1700868  填空 · 九年级数学', font=f_b, fill=INK)
d.text((x0, y0 + 58), u'卷《专题25 圆的有关计算（共53题）》', font=f_s, fill=SUB)
d.text((x0, y0 + 86), u'前：…则其侧面展开图的面积为', font=f_s, fill=RED)
d.text((x0, y0 + 112), u'      （断在“为”字，无空位无句号）', font=f_s, fill=SUB)
d.text((x0, y0 + 138), u'后：…则其侧面展开图的面积为　　．', font=f_s, fill=GRN)
d.text((x0, y0 + 164), u'      答案 60πcm² 与空位对上了', font=f_s, fill=SUB)

d.line([x0, y0 + 196, x0 + 340, y0 + 196], fill=(232, 236, 242))
d.text((x0, y0 + 210), u'#1752126  填空 · 九年级数学', font=f_b, fill=INK)
d.text((x0, y0 + 234), u'卷《专项14-整式乘法与因式分解求值》', font=f_s, fill=SUB)
d.text((x0, y0 + 262), u'前：…则m +1/3 n的值为 (1)/(3', font=f_s, fill=RED)
d.text((x0, y0 + 288), u'      （未闭合分数，正是答案 1/3 残片）', font=f_s, fill=SUB)
d.text((x0, y0 + 314), u'后：…则m +1/3 n的值为　　．', font=f_s, fill=GRN)

d.line([x0, y0 + 346, x0 + 340, y0 + 346], fill=(232, 236, 242))
d.text((x0, y0 + 360), u'两个字段单看都正常，', font=f_s, fill=SUB)
d.text((x0, y0 + 380), u'断句只有渲染到页面才看得见 →', font=f_s, fill=INK)
d.text((x0, y0 + 400), u'先截图再定性，别只看库里字段。', font=f_s, fill=INK)

# 中：根因与判据
x1 = 446
d.text((x1, y0), u'② 根因与判据', font=f_h, fill=ACC)
d.text((x1, y0 + 34), u'卷 #733678：106 行 = 53 题 × 2', font=f_b, fill=INK)
d.text((x1, y0 + 56), u'学生版行 + 答案版行双份入库', font=f_s, fill=SUB)
d.text((x1, y0 + 76), u'答案版行去答案时，把空位和句号一起切走', font=f_s, fill=SUB)

d.text((x1, y0 + 110), u'A 形态：分数型答案 · 7 条', font=f_h, fill=INK)
d.text((x1, y0 + 138), u'尾部 (数)/(数 且括号不平衡', font=f_s, fill=SUB)
d.text((x1, y0 + 158), u'+ 残片数值 == 答案归一值', font=f_s, fill=SUB)
d.text((x1, y0 + 178), u'→ 切残片 + 尾补“　　．”', font=f_s, fill=GRN)

d.text((x1, y0 + 216), u'B 形态：题干断句 · 1,520 条', font=f_h, fill=INK)
d.text((x1, y0 + 244), u'fill + 答案非空 + 尾字是 为/是/面积/值/长', font=f_s, fill=SUB)
d.text((x1, y0 + 264), u'+ 末尾无标点 + 尾 12 字内无图', font=f_s, fill=SUB)
d.text((x1, y0 + 284), u'+ 题干 ≥12 字 → 尾补“　　．”', font=f_s, fill=GRN)
d.text((x1, y0 + 306), u'（其中在池 957）', font=f_s, fill=SUB)

d.text((x1, y0 + 340), u'不动：残片 ≠ 答案 10 条', font=f_h, fill=INK)
d.text((x1, y0 + 368), u'算式中间被截断（…+5(1)/(208），答案为空，', font=f_s, fill=SUB)
d.text((x1, y0 + 388), u'切掉会毁算式 → 归「题干不完整」旧族', font=f_s, fill=SUB)

d.text((x1, y0 + 424), u'复扫两族：0 / 0', font=f_h, fill=GRN)

# 右：验收
x2 = 846
d.text((x2, y0), u'③ 验收、回滚与后续', font=f_h, fill=ACC)
yy = y0 + 36
for k, v in [(u'池量', u'664,272 不变'), (u'Golden 真值', u'10/10'),
             (u'基线 34,699 卷', u'3,889 卷变，题数全 N→N'),
             (u'备份 _d440_bak', u'1,527 行'), (u'/q/1700868', u'断句已消 · 200'),
             (u'/q/1752126', u'残片已消 · 200')]:
    d.text((x2, yy), k, font=f_s, fill=SUB)
    d.text((x2 + 330 - d.textlength(v, font=f_s), yy), v, font=f_s, fill=INK)
    yy += 26

d.line([x2, yy + 8, x2 + 340, yy + 8], fill=(232, 236, 242))
yy += 24
d.text((x2, yy), u'结构性根因（后续）', font=f_h, fill=INK)
yy += 30
d.text((x2, yy), u'同卷学生版行 + 答案版行双份入库，', font=f_s, fill=SUB)
d.text((x2, yy + 20), u'只在 questions.is_final 上区分，', font=f_s, fill=SUB)
d.text((x2, yy + 40), u'resources 层还没标 dup_of。', font=f_s, fill=SUB)
d.text((x2, yy + 60), u'本批修的是呈现；要彻底去重需按卷判定。', font=f_s, fill=INK)

d.text((x2, yy + 96), u'规则：解析规则.md §D440 已追加', font=f_s, fill=GRN)

out = r'E:\jin\netclass\data\export\D440_答案版行残尾_2026-12-15.png'
img.save(out)
print('saved', out, img.size)


# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

W, H = 1240, 680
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

d.text((40, 26), u'D439 题干混入卷面装饰行：全库 4,825 题切除', font=f_title, fill=INK)
d.text((40, 68), u'报错 #1900569 #1890211 · 纯删除 · 池量不变 · Golden 10/10 · 可整批回滚', font=f_s, fill=SUB)

for (x, w) in ((40, 370), (430, 370), (830, 370)):
    d.rounded_rectangle([x, 100, x + w, 640], radius=12, fill=CARD, outline=(226, 230, 236))

x0, y0 = 56, 118
d.text((x0, y0), u'① 报题与修复前后', font=f_h, fill=ACC)
d.text((x0, y0 + 34), u'#1900569  九年级数学 · choice', font=f_b, fill=INK)
d.text((x0, y0 + 56), u'卷《第04讲 三角形的证明与计算（测试）》', font=f_s, fill=SUB)
d.text((x0, y0 + 88), u'前：…正确的个数是（）', font=f_s, fill=SUB)
d.text((x0, y0 + 106), u'      测试 专题04 三角形的证明与计算（学生版）', font=f_s, fill=RED)
d.text((x0, y0 + 124), u'      【IMG:p734788_x3_1_54.png】', font=f_s, fill=SUB)
d.text((x0, y0 + 152), u'后：…正确的个数是（）', font=f_s, fill=SUB)
d.text((x0, y0 + 170), u'      【IMG:p734788_x3_1_54.png】  真图保留', font=f_s, fill=GRN)

d.line([x0, y0 + 208, x0 + 340, y0 + 208], fill=(232, 236, 242))
d.text((x0, y0 + 222), u'#1890211  九年级数学 · solve', font=f_b, fill=INK)
d.text((x0, y0 + 244), u'卷《第10讲 一次函数的图象与性质（练习）》', font=f_s, fill=SUB)
d.text((x0, y0 + 276), u'前：…第 n 个小三角形的面积是（用含 n 的式子', font=f_s, fill=SUB)
d.text((x0, y0 + 294), u'      表示）【IMG:p734422_p8_1.png】', font=f_s, fill=SUB)
d.text((x0, y0 + 312), u'      → 题型 10 与一次函数有关的新定义问题', font=f_s, fill=RED)
d.text((x0, y0 + 344), u'后：…面积是（用含 n 的式子表示）', font=f_s, fill=GRN)

d.line([x0, y0 + 382, x0 + 340, y0 + 382], fill=(232, 236, 242))
d.text((x0, y0 + 396), u'解析字段同样混入同款角标：', font=f_b, fill=INK)
d.text((x0, y0 + 418), u'前：…求输出 D 的化简结果 → 题型 07 …', font=f_s, fill=SUB)
d.text((x0, y0 + 436), u'后：…求输出 D 的化简结果（角标已切）', font=f_s, fill=GRN)
d.text((x0, y0 + 472), u'两类装饰：版别后缀（学生版/解析版）', font=f_s, fill=SUB)
d.text((x0, y0 + 490), u'＋题型角标 → 题型 NN，均非题干内容', font=f_s, fill=SUB)

x1 = 446
d.text((x1, y0), u'② 全库扫描 → 分流处置', font=f_h, fill=ACC)
rows = [(u'题干候选', u'5,440 题'), (u'  含 → 角标', u'369'), (u'  含（学生版）', u'3,746'),
        (u'  含（解析版）', u'1,345'), (u'  尾部(<25字)', u'2,723'), (u'  中段插句', u'2,350'),
        (u'  角标后仍带图', u'23')]
yy = y0 + 36
for k, v in rows:
    d.text((x1, yy), k, font=f_s, fill=SUB if k.startswith(u'  ') else INK)
    d.text((x1 + 330 - d.textlength(v, font=f_s), yy), v, font=f_s, fill=INK)
    yy += 24

d.line([x1, yy + 8, x1 + 340, yy + 8], fill=(232, 236, 242))
yy += 22
d.text((x1, yy), u'实际处置（纯删除）', font=f_h, fill=INK)
yy += 34
for k, v, c in [(u'stem 题干', u'4,825 题 / 2,085 卷', GRN), (u'options 选项', u'587 题', GRN),
                (u'analysis 解析', u'26,822 题', GRN), (u'残余（不动，另一族）', u'stem 619 · 选项 4,128', SUB)]:
    d.text((x1, yy), k, font=f_s, fill=INK)
    d.text((x1 + 330 - d.textlength(v, font=f_s), yy), v, font=f_s, fill=c)
    yy += 26

d.line([x1, yy + 6, x1 + 340, yy + 6], fill=(232, 236, 242))
yy += 20
d.text((x1, yy), u'处置比例', font=f_h, fill=INK)
yy += 32
d.text((x1, yy), u'候选 5,440  →  已处置 4,825（88.7%）', font=f_s, fill=SUB)
d.rectangle([x1, yy + 26, x1 + 340, yy + 44], fill=(236, 239, 244))
d.rectangle([x1, yy + 26, x1 + int(340 * 0.887), yy + 44], fill=ACC)
d.text((x1, yy + 56), u'题干恢复连续，图上屏位置不变', font=f_s, fill=SUB)

x2 = 846
d.text((x2, y0), u'③ 判据 5 条 + 验收', font=f_h, fill=ACC)
lines = [(u'1', u'角标切到行尾或下一张图之前', False),
         (u'', u'（23 条其后仍带真图，不能砍到串尾）', True),
         (u'2', u'整行标题优先：≤52 字 + 标题词', False),
         (u'', u'+ 无句末标点 + 括号成对', True),
         (u'3', u'token 模式先连吃再验关键词', False),
         (u'', u'（先验关键词会漏掉无关键词标题）', True),
         (u'4', u'改后 ≥12 字 ≥3 汉字，括号成对', False),
         (u'5', u'只做纯删除，不再正则修左尾', False),
         (u'', u'（修左尾会把“下列说法中”削成“列说法中”）', True)]
yy = y0 + 34
for n, t, small in lines:
    if n:
        d.text((x2, yy), n, font=f_b, fill=ACC)
        d.text((x2 + 18, yy), t, font=f_s, fill=INK)
        yy += 23
    else:
        d.text((x2 + 18, yy), t, font=f_s, fill=SUB)
        yy += 21

d.line([x2, yy + 8, x2 + 340, yy + 8], fill=(232, 236, 242))
yy += 22
d.text((x2, yy), u'验收', font=f_h, fill=INK)
yy += 30
for k, v in [(u'池量', u'664,272 不变'), (u'manual_block', u'184,887'), (u'Golden 真值', u'10/10'),
             (u'基线 34,699 卷', u'1,129 卷变，题数全 N→N'), (u'txt_bad 在池', u'0'),
             (u'/q/1900569 页面', u'无装饰行 · 200')]:
    d.text((x2, yy), k, font=f_s, fill=SUB)
    d.text((x2 + 330 - d.textlength(v, font=f_s), yy), v, font=f_s, fill=INK)
    yy += 24

d.text((x2, yy + 12), u'回滚：_d439_bak 4,825 / _d439_o_bak 587', font=f_s, fill=SUB)
d.text((x2 + 14, yy + 30), u'_d439_a_bak 26,822（按 id 覆盖）', font=f_s, fill=SUB)
d.text((x2, yy + 52), u'规则：解析规则.md §D439 已追加', font=f_s, fill=GRN)

out = r'E:\jin\netclass\data\export\D439_装饰行混入题干_2026-12-15.png'
img.save(out)
print('saved', out, img.size)



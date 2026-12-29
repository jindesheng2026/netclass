# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os

OUT = r'E:\jin\netclass\data\export\引擎指纹与Golden回归_20261214.png'
W = 1560
F = r'C:\Windows\Fonts\msyh.ttc'
def f(sz, bold=False):
    return ImageFont.truetype(F, sz, index=0 if not bold else 0)
FT = f(44); FS = f(24); FB = f(26); FM = f(22); FL = f(20)

NAVY = (18, 50, 92)
INK = (30, 30, 30)
GREY = (105, 105, 105)
RED = (178, 34, 34)
GREEN = (22, 110, 60)
BG = (255, 255, 255)
CARD = (246, 247, 250)
BEIGE = (245, 241, 230)
LINE = (206, 210, 219)

items = []

# ---------- 页头 ----------
def header(d, y):
    d.rectangle([0, 0, W, 132], fill=NAVY)
    d.text((60, 30), '题库不再“修不完”：引擎指纹 + Golden 回归集', font=FT, fill=(255, 255, 255))
    d.text((60, 86), '2026-12-14  D400 引擎指纹（已完成） · D401 Golden 回归集（已完成）', font=FM, fill=(196, 214, 240))
    return 132

def kpi(d, y):
    d.rectangle([40, y, W - 40, y + 116], fill=BEIGE, outline=(216, 207, 174))
    cells = [
        ('14 个模块 → 1 个指纹', '6850ed82f7de'),
        ('历史卷全部待重解析', '49,734 卷'),
        ('真值 / 基线', '10 题 / 34,855 卷'),
        ('全库校验耗时', '7.5 秒'),
    ]
    cw = (W - 80) / 4
    for i, (a, b) in enumerate(cells):
        x = 40 + cw * i
        d.text((x + 24, y + 20), a, font=FL, fill=(120, 100, 60))
        d.text((x + 24, y + 56), b, font=f(30), fill=(80, 60, 20))
        if i: d.line([x, y + 16, x, y + 100], fill=(214, 204, 168))
    return y + 116

def block(d, y, tag, title, sub, lines, color, boxw):
    h = 62 + len(lines) * 34 + 26
    d.rounded_rectangle([40, y, 40 + boxw, y + h], radius=10, fill=CARD, outline=LINE)
    d.rectangle([40, y, 46, y + h], fill=color)
    d.text((66, y + 14), tag, font=f(22), fill=color)
    d.text((66 + 46, y + 12), title, font=FB, fill=INK)
    d.text((66, y + 40), sub, font=FL, fill=GREY)
    yy = y + 72
    for ln in lines:
        mark = ln[0]
        txt = ln[1:]
        d.text((70, yy), mark, font=FM, fill=color if mark in '√×' else GREY)
        d.text((96, yy), txt, font=FM, fill=INK)
        yy += 34
    return y + h + 18

img = Image.new('RGB', (W, 2200), BG)
d = ImageDraw.Draw(img)
y = header(d, 0)
y = kpi(d, y + 22)

below = [
 ('①', '引擎指纹已上线', '改了解析代码，系统自己知道哪些卷需要重跑',
  ['√ 14 个决定解析结果的模块，sha1 取 12 位合成一个版本号',
   '√ 每次解析入库自动写 resources.parser_ver，不用手工记账',
   '√ 存量 49,734 卷 parser_ver 为空，自动判定“从未按当前引擎跑过”',
   '√ 新增 stale.py：按学段/学科/解析版/题数排优先级出重跑队列',
   '√ 端到端自测：临时卷跑完写戳、判定一致、清理干净（残留 0）'],
  NAVY),
 ('②', 'Golden 回归集已上线', '改完跑一遍，7.5 秒就能知道有没有改坏',
  ['√ 真值层：已逐字对照原卷修好的 10 题冻结成硬真值',
   '√ 基线层：34,855 卷的卷级签名快照，任何批量脚本动了库立刻暴露',
   '√ 退出码 0 可上线 / 1 禁止上线，可直接挂进自动化',
   '√ 破坏性自测：给任意一题加 1 个字符 → 基线立刻报出该卷，退出码 1',
   '√ 破坏性自测：改 #2100421 答案 → 真值校验 9 通过 1 失败，直指题号',
   '√ 单卷比对：重解析前先看会改哪几题，739072 差异 10 题 → 1 题'],
  (122, 31, 31)),
 ('※', '已经暴露出的新事实', '这张卡之外，比对还顺手抓到一个引擎缺陷',
  ['× 739072 那道题的表格，重解析后数字仍被切成 wmf 图片占位',
   '  说明“表格只剩表头”不是清洗脚本删的，是公式对象没被文字化',
   '  这条要等 ③ 按卷重解析 + 审差异才能真正收敛'],
  (150, 100, 20)),
]

for tag, title, sub, lines, color in below:
    y = block(d, y, tag, title, sub, lines, color, W - 80)

# 底部结论条
y += 6
d.rounded_rectangle([40, y, W - 40, y + 92], radius=10, fill=(238, 244, 238), outline=(180, 205, 180))
d.text((70, y + 16), '从今天起的规矩：改解析引擎、跑批量清洗脚本，先跑 golden.py check；差异不为 0，不许上线。',
       font=f(24), fill=(22, 90, 50))
d.text((70, y + 54), '脚本：engines.py / stale.py / golden.py    数据：data\\golden\\truth_seed.json',
       font=FL, fill=GREY)
y += 92

img = img.crop((0, 0, W, y + 62))
d2 = ImageDraw.Draw(img)
d2.line([40, y + 12, W - 40, y + 12], fill=(225, 225, 225))
d2.text((40, y + 26), 'E:\\jin\\netclass\\data\\export\\引擎指纹与Golden回归_20261214.png',
        font=f(18), fill=(170, 170, 170))
img.save(OUT)
print('OK', img.size, OUT)

# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

W, PAD = 1560, 56
NAVY, RED, GREEN, GREY = '#12325a', '#7a1f1f', '#1c6b3a', '#5a5a5a'
BEIGE, BEIGE2, LINE = '#f5f1e6', '#d8cfae', '#cfc6a8'
F = 'C:/Windows/Fonts/msyh.ttc'
def f(sz): return ImageFont.truetype(F, sz, index=0)
title_f, sub_f, kpi_n, kpi_l = f(42), f(23), f(34), f(19)
sec_f, body_f, small = f(29), f(22), f(19)

img = Image.new('RGB', (W, 2200), 'white')
d = ImageDraw.Draw(img)
y = 0
d.rectangle([0, 0, W, 132], fill=RED)
d.text((PAD, 30), '预演 30 卷：判定拦住了「批量替换」', font=title_f, fill='white')
d.text((PAD, 94), 'D404　可换 ≠ 可信 · 落库须 --reviewed · 本轮实际落库 0 卷', font=sub_f, fill='#f0dcdc')
y = 132

kpis = [('30 卷 / 684 题', '跨学段随机样本'),
        ('11.0%', '逐字全同 75 题'),
        ('12 / 10 / 1', '别换 / 人工看 / 可换'),
        ('1 / 1 / 5', '对不齐 / 不动 / 抽不出'),
        ('0 卷', '真正落库')]
kw = (W - 2 * PAD - 4 * 14) / 5
y += 28
for i, (n, l) in enumerate(kpis):
    x = PAD + i * (kw + 14)
    d.rectangle([x, y, x + kw, y + 106], fill=BEIGE, outline=BEIGE2, width=2)
    d.text((x + 14, y + 16), n, font=kpi_n, fill=RED if i in (2, 4) else NAVY)
    d.text((x + 14, y + 68), l, font=small, fill=GREY)
y += 106 + 34

def section(t, color=RED):
    global y
    d.rectangle([PAD, y + 4, PAD + 6, y + 40], fill=color)
    d.text((PAD + 20, y), t, font=sec_f, fill=color)
    y += 52

def body(items, gap=34):
    global y
    for ln, c in items:
        d.text((PAD + 20, y), ln, font=body_f, fill=c or '#222222')
        y += gap

section('一、两例「可换」经核对全是假象')
body([('卷 43965：判可换。实查「出勤率」那题 库答案 94 → 引擎答案 √；新增 6 题的 √/× 全来自判断题段。', '#222222'),
      ('卷 35416：判可换。新增两题答案分别是 6 8 85 和 55>48 18<21 62>54，是填空题段错配到应用题。', '#222222'),
      ('两例都属「答案两边都有、但内容不同」——结构判据判不了谁对，所以已单列为「答案变」，一律转人工。', RED)])
y += 16

section('二、对齐必须过内容相似度')
body([('src_seq 在重解析后会重排（卷 43965 同一道题 5→7），只按编号配会把答案串到别的题上。', '#222222'),
      ('更糟的是「号对、内容错」也会被算成全同，判定因此虚高。', '#222222'),
      ('现在要求：编号相同 且 题干归一化相似度 ≥0.6 才算同一题，否则算未配对。', GREEN)])
y += 16

section('三、新增两类必须单列的结论')
rows = [('对不齐', '配对率 <50%，编号体系已变，任何逐条比较都无意义，只能翻原卷', '#b07d18'),
        ('抽不出', '引擎整卷出 0 题（口算题卡 / 扫描件 / 竖式卷），库里有题就绝不能替换', RED)]
for name, desc, col in rows:
    d.rectangle([PAD + 20, y, PAD + 168, y + 40], fill=BEIGE, outline=BEIGE2, width=1)
    d.text((PAD + 34, y + 8), name, font=body_f, fill=col)
    d.text((PAD + 186, y + 8), desc, font=small, fill='#333333')
    y += 48
y += 12
body([('这两类比「不动」更危险：平均数会把它吞掉，看起来像「没问题」。', GREY)])
y += 12

section('四、③ 新流程：按卷，不再按题号')
body([('1. replay.py --rid <卷>  预演整卷（正式库只读）。', '#222222'),
      ('2. 出审阅单：按卷 KPI + 逐条「库=… → 新=…」，人工照单核对。', '#222222'),
      ('3. 只有人工过审后才 --apply --reviewed 落库；按 src_seq 原地改、保留 id、落前整卷备份。', '#222222'),
      ('4. 单题修补仅在「整卷预演只有这一题坏、其余逐字相同」时允许，且必须留备份表。', '#222222')])
y += 20
d.rectangle([PAD, y, W - PAD, y + 4], fill=LINE)
y += 26
d.text((PAD, y), '本轮净收益是证明了「不能批量替换」，不是修好了多少题 —— 这恰好是之前几十次反馈反复踩的坑。', font=body_f, fill=RED)
y += 38
d.text((PAD, y), '答案侧实测：丢 60 / 补 33 / 两边不同 27。引擎在答案抽取上确实退化了，这是下一个该修的具体缺陷形态。', font=body_f, fill=NAVY)
y += 56

img = img.crop((0, 0, W, y))
img.save(r'data\export\预演30卷_判定结果_20261215.png')
print('已生成', img.size)

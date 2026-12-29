# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

W = 1560
PAD = 56
NAVY = '#12325a'
RED = '#7a1f1f'
GREEN = '#1c6b3a'
GREY = '#5a5a5a'
BEIGE = '#f5f1e6'
BEIGE2 = '#d8cfae'
LINE = '#cfc6a8'

F = 'C:/Windows/Fonts/msyh.ttc'
def f(sz, bold=False):
    return ImageFont.truetype(F, sz, index=0)

title_f, sub_f = f(44), f(23)
kpi_n, kpi_l = f(38), f(19)
sec_f, body_f, mono_f = f(29), f(22), f(21)
small = f(19)

img = Image.new('RGB', (W, 2400), 'white')
d = ImageDraw.Draw(img)

y = 0
d.rectangle([0, 0, W, 132], fill=NAVY)
d.text((PAD, 30), '可重放流水线：预演 → 判定 → 原地落库', font=title_f, fill='white')
d.text((PAD, 92), 'D403　正式库全程只读 · 落库前整卷备份 · 不换 qid', font=sub_f, fill='#d6e0ef')
y = 132

# ---- KPI 行 ----
kpis = [('8 卷 / 157 题', '沙盒复现 169 题'),
        ('31.8%', '逐字全同 50 题'),
        ('7 / 1 / 0', '别换 / 人工看 / 可换'),
        ('丢 22 / 补 5', '答案丢失 / 补回'),
        ('id 3/3', '落库往返全保留')]
kw = (W - 2 * PAD - 4 * 14) / 5
y += 28
for i, (n, l) in enumerate(kpis):
    x = PAD + i * (kw + 14)
    d.rectangle([x, y, x + kw, y + 108], fill=BEIGE, outline=BEIGE2, width=2)
    d.text((x + 16, y + 18), n, font=kpi_n, fill=NAVY)
    d.text((x + 16, y + 70), l, font=small, fill=GREY)
y += 108 + 34


def section(t, color=NAVY):
    global y
    d.rectangle([PAD, y + 4, PAD + 6, y + 40], fill=color)
    d.text((PAD + 20, y), t, font=sec_f, fill=color)
    y += 52


def body(lines, indent=20, color='#222222', gap=34):
    global y
    for ln, c in lines:
        d.text((PAD + indent, y), ln, font=body_f, fill=c or color)
        y += gap


section('一、为什么以前修不完')
body([('· save_questions 里那条链（15 步）本身是流水线，但它不能在库外预演。', '#222222'),
      ('· 想验证改动只能真跑；真跑就改库、换 qid、删旧题 —— 等于上线即生效。', '#222222'),
      ('· 出问题再写脚本事后补，补完又撞上另一族判据。这就是反复报错、反复修的机制。', RED)])
y += 16

section('二、重放器怎么跑（正式库只读）')
body([('1. 建沙盒小库：DDL 照抄正式库 sqlite_master（db.SCHEMA 缺 sz_set / parser_ver 等后加列）。', '#222222'),
      ('2. 装入这卷 resources 行 + 当前 questions —— answer_carry 靠旧题回填答案，空库预演答案全空、差异是假的。', '#222222'),
      ('3. db.DB_PATH 临时指向沙盒，直接调 ingest.parse_one(rid, force=True)，整条链照跑。', '#222222'),
      ('4. 预演结果 = 真重解析会写进去的东西，逐字可比。跑完沙盒即删。', GREEN)])
y += 16

section('三、确定性 + 判定闸（只认结构）')
body([('同卷跑两遍必须逐字相同：卷 739072 两遍各 10 题、卷 740660 两遍各 17 题，差异 0。', '#222222'),
      ('不一致就说明链里有随机或外部状态，不能进批量。', GREY)])
y += 14
rows = [('可换', '有净收益（答案补回 / 题干补全 / 题型纠正），且无任何丢失', GREEN),
        ('人工看', '既有补回又有丢失，必须人眼过一遍', '#b07d18'),
        ('别换', '答案丢失、题干缩水 >30%、选项丢失、题数掉 >30%', RED),
        ('不动', '只有解析文字或 pickable 变化，不影响可用性', GREY)]
for name, desc, col in rows:
    d.rectangle([PAD + 20, y, PAD + 150, y + 40], fill=BEIGE, outline=BEIGE2, width=1)
    d.text((PAD + 34, y + 8), name, font=body_f, fill=col)
    d.text((PAD + 170, y + 8), desc, font=small, fill='#333333')
    y += 48
y += 10

section('四、落库：按 src_seq 原地改，不换 qid')
body([('· 命中的题原地 UPDATE，保留原 id —— 引用不断（质检台账、组卷、错题本都不受影响）。', '#222222'),
      ('· 沙盒多出的题插新行；库里多出来、沙盒没有的题只 pickable=0 留痕，不删。', '#222222'),
      ('· 落库前整卷备份 _replay_<rid>_bak，随时可还原。', '#222222'),
      ('· 往返实测（卷 15923）：id 保留 3/3、计数不变；从备份还原逐字复原「是」；Golden 仍 10 通过 / 34,855 卷基线 0 变化。', GREEN)])
y += 16

d.rectangle([PAD, y, W - PAD, y + 4], fill=LINE)
y += 26
d.text((PAD, y), '结论：以后每次改引擎，先跑样本预演 → 看判定 → 只对「可换」的卷落库。', font=body_f, fill=NAVY)
y += 36
d.text((PAD, y), '这一批 8 卷判出「别换 7 / 人工看 1 / 可换 0」—— 说明现状比当前引擎更好，批量替换只会更差。闸门当场拦住了。', font=body_f, fill=RED)
y += 60

img = img.crop((0, 0, W, y))
img.save(r'data\export\可重放流水线_20261215.png')
print('已生成', img.size)

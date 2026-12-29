# -*- coding: utf-8 -*-
"""D405 交付卡：答案错配守卫"""
from PIL import Image, ImageDraw, ImageFont

W = 1560
PAD = 44
F_T = r'C:\Windows\Fonts\msyhbd.ttc'
F_R = r'C:\Windows\Fonts\msyh.ttc'
INK = (28, 30, 34)
SUB = (108, 112, 120)
RED = (176, 42, 42)
GRN = (22, 118, 76)
BLU = (32, 78, 148)
BG = (252, 252, 250)
BOX = (240, 240, 236)

t = ImageFont.truetype(F_T, 42)
h2 = ImageFont.truetype(F_T, 27)
b = ImageFont.truetype(F_R, 23)
m = ImageFont.truetype(F_R, 21)
sm = ImageFont.truetype(F_R, 19)


def wrap(d, txt, font, maxw):
    lines, cur = [], ''
    for ch in txt:
        if ch == '\n':
            lines.append(cur); cur = ''; continue
        if d.textlength(cur + ch, font=font) > maxw:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


img = Image.new('RGB', (W, 4000), BG)
d = ImageDraw.Draw(img)
y = PAD

# 页头
d.rectangle([0, 0, W, 118], fill=(31, 58, 42))
d.text((PAD, 26), 'D405  答案错配守卫：在入库处拦，不再按题号跨板块硬配', font=t, fill=(255, 255, 255))
d.text((PAD, 84), '2026-12-15 · 卷 43133 实证 · 全库 185 条 / 153 卷', font=sm, fill=(214, 232, 220))
y = 150


def sec(title, color=INK):
    global y
    d.text((PAD, y), title, font=h2, fill=color)
    y += 42


def line(txt, font=b, color=INK, x=PAD, maxw=W - 2 * PAD, gap=8):
    global y
    for ln in wrap(d, txt, font, maxw - (x - PAD)):
        d.text((x, y), ln, font=font, fill=color)
        y += font.size + gap


def box(lines, color=INK, fill=BOX, font=m, lead=6):
    global y
    hh = sum(font.size + 12 for _ in lines) + 20
    d.rectangle([PAD, y, W - PAD, y + hh], fill=fill, outline=(222, 222, 216))
    yy = y + 12
    for ln in lines:
        for seg in wrap(d, ln, font, W - 2 * PAD - 36):
            d.text((PAD + 18, yy), seg, font=font, fill=color)
            yy += font.size + 12
    y += hh + 16


sec('一、根因：答案段按题号跨板块兜底', RED)
box([
    '原卷（43133）：二、仔细判一判 … 1.x  2.√  3.√  4.√  5.x   ← 一整块判断题答案',
    '解析器：by_key[(cur_sec,cur)] 板块映射已有，但留着 flat.get(_num) 兜底 ——',
    '　　　　同号只有一个候选就直接给，于是这块 x/√ 配给了后面板块的第 1~5 题。',
    '后果：8 分的作图/综合题答案是 √；原卷根本没有这个答案。',
    '处置：不逐分支追（分支还会新增），改在 ingest.save_questions 统一拦 —— 任何路径出的答案都过这一关。',
], color=(92, 20, 20))

sec('二、判据：只认题面结构', BLU)
box([
    'A 对错符号 √ x 对 错｜作图/操作题（画·作图·平移·旋转·方格·标出）；或求解题（≥70 字 / 求·计算·列式·证明）；或 ≥2 个多小问标号（1）（2）',
    'B 裸数串 6 8 85｜qtype=solve 且有设问 多少·几…·求·怎样，且不是 简便·直接写出·口算·列式·竖式',
    'C 比较串 55>48 18<21 62>54｜qtype=solve、≥3 处比较符、无中文，且不是排序类',
    '例外放行：题型 judge / 判断填空位（）（____）/ 含 判断·□·画“√” / 从小到大·排列·排序',
    '命中即清空：answer 空、has_answer=0、留痕「答案疑错配（…），原值 X，待补」→ 前台显示待补答案',
], color=(18, 40, 74))

sec('三、判据改了三轮（不藏过程，避免退回粗口径）', SUB)
box([
    '1) 首版只看题干尾部是不是（） → 43133 清 4 条，但库里「带（）+ 后面跟思路分析」的判断题被误判。',
    '2) 放宽成「任意位置有（）」 → 43133 只剩 1 条：多小问大题的（1）填空把闸门顶开。',
    '3) 加「多小问标号 ≥2」结构判据 → 43133 五题全清，判断题 400 题 0 误杀。',
], color=SUB)

sec('四、回归实测', GRN)
rows = [
    ('判断题大户 6 卷 / 400 题有答案', '清空 0 条（零误杀）'),
    ('卷 43133', '清 4 条（13~16 题 x/√），答案 7 → 4'),
    ('卷 35416', '清 2 条（6 8 85、比较串），答案 2 → 0'),
    ('全库同判据复核', '命中 185 条 / 153 卷，抽样 15 条逐条核为真错配'),
    ('落库', '185 条，逐卷 _ag<rid>_bak 备份，值已变则跳过'),
    ('有答案题', '673,425 → 673,240'),
    ('Golden', '重建 34,855 卷后 check 通过（10 真值 / 0 变化）'),
    ('引擎指纹', '6850ed82f7de → ac6f3d8a9990（ans_guard 已纳入清单）'),
]
for k, v in rows:
    d.text((PAD + 10, y), k, font=m, fill=INK)
    d.text((PAD + 470, y), v, font=m, fill=GRN if '0 条' in v or '通过' in v else INK)
    y += m.size + 12
y += 16

sec('五、与 D404 的口径写死（之前含糊的地方）', RED)
box([
    '卷级替换 = 整卷重解析换题 → 必须 replay --apply --reviewed，人工过审。',
    '字段级降级 = 只清一个可疑字段（答案/配图），不删题、不动题干、不改题号 → 可批量，但要可复现判据 + 逐卷备份 + 台账 + 事后续 Golden。',
    '两条都禁止「按 qid 直接手改」；差别只在证据强度。',
    '残留：parser._merge_block_answers 的 flat.get(_num) 兜底没删，错答案被拦住，但板块归属本身仍错。',
    '下一步（单独立项）：给 q 记 _sec_name，答案只在同板块内合并。',
], color=(92, 20, 20))

y += 6
d.line([(PAD, y), (W - PAD, y)], fill=(210, 210, 204))
y += 16
d.text((PAD, y), '文件：ans_guard.py（新）· ingest.py:248 前接线 · engines.py 清单 · 解析规则.md §D405', font=sm, fill=SUB)
y += 30
d.text((PAD, y), '台账：data\\export\\答案错配_守卫复核_20261215.json / 答案错配_守卫处置台账_20261215.json', font=sm, fill=SUB)
y += 44

img = img.crop((0, 0, W, y))
out = r'E:\jin\netclass\data\export\答案错配守卫_20261215.png'
img.save(out)
print(out, img.size)

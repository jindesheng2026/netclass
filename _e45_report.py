# -*- coding: utf-8 -*-
import json
import os
import sqlite3

from PIL import Image, ImageDraw, ImageFont

EXP = r"E:\jin\netclass\data\export"
RULE = r"E:\jin\netclass\解析规则.md"
DB = r"E:\jin\netclass\data\app.db"
STAMP = "2026-12-15"

con = sqlite3.connect(DB)
con.execute("PRAGMA busy_timeout=900000")
plan = json.load(open(os.path.join(EXP, '_d435_plan.json'), encoding='utf-8'))
n_fix, n_blk, n_ask = len(plan['fix']), len(plan['block']), len(plan['ask'])
n_fix_pool = sum(1 for x in plan['fix'] if x['pickable'] == 1)
n_blk_pool = sum(1 for x in plan['block'] if x['pickable'] == 1)
n_ask_pool = sum(1 for x in plan['ask'] if x['pickable'] == 1)
pool = con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
bad_in_pool = con.execute('SELECT COUNT(*) FROM questions WHERE txt_bad=1 AND pickable=1').fetchone()[0]
mb = con.execute('SELECT COUNT(*) FROM manual_block').fetchone()[0]
sample = con.execute('SELECT stem,answer FROM questions WHERE id=1735042').fetchone()

MD = """# D435 题干里带答案：全库截断（#1735042 起）

## 你报的这题
`#1735042`（735361《16-二次根式的加减-专题训练》，填空，seq 39）

- 修前题干：`（道里区期末）若x =√(5)+ 1，y =√(5)− 1，则 (x−y)/(x²−y²) 的值为 (√(5))/(10)`
- 修后题干：`…的值为`；答案 `(√(5))/(10)` 保留、`has_answer=1`、仍在池
- 原卷核对（同一 docx 抽文本）：卷内同一道题出现两行 ——
  - `15．（道里区期末）…的值为  ．`（空白，学生版）
  - `15．（道里区期末）…的值为  (√(5))/(10)  ．`（带答案版）

解析取的是带答案那一行，于是答案被当成题干正文抽了进来。库里只入了一条，没有双录。

## 全库同类（1,148,277 道题逐题扫）
判据：`answer` 归一化（去空白、全/半角标点、去尾标点）后长度 ≥2，且题干**尾部**正好是这段答案。

| 结果 | 条数 | 其中在池 |
|---|---|---|
| 可安全截断（已写库） | 1,923 | 1,184 |
| 截不干净、整题拦 | 63 | 8 |
| 只标不改（待核） | 217 | 126 |

只标不改的 217 条不是漏做，是三条护栏主动挡下来的：

1. **边界粘数字**：答案 `25` 命中题干末尾 `=1.25`，切完变成 `=1` —— 明显是把一个更长数字串切断了，不修；
2. **题干多处已填同一答案**：答案在题干里出现两次及以上（`说明发声的物体在 振动 …鼓面在振动`），属「填空的空被填上了答案」另一形态，不是尾部粘连，留待另案；
3. **抄写/示范类**：题干带「抄写 / 照样子 / 用楷书 / 涂一涂」等指令，答案往往就是示范文本，人工判。

## 顺带处理的一类
答案字段抽成**板块标题**的（`素养提升我最强`、`五、实践操作`、`二次根式的乘除答案`）：删题干尾部这段，同时把 `answer` 清空、`has_answer=0` 改回待补 —— 答案字段本身就错，留着会把栏目名当答案发给学生。

## 一个副作用，已收口
截断后有 15 道原本因「题干过长/混答案」被出池的题回到了池里，但题干尾部还残留着答案区标题（`3.1.1 从算式到方程(2)答案`）。这类题答案字段是整卷答案、本来就判不了分，全部重新写进 `manual_block` 出池。

## 验收
- 在池：664,523 → **664,515**（新出池 8 + 副作用回池 15 再出池）
- `txt_bad=1` 且在池 **0**
- 截断的 1,923 条复扫，命中 **0**（说明一次修净）
- Golden 真值 10/10；基线 34,699 卷 **0 卷内容变化**；引擎指纹 `21d5c47a622d` 未变
- 备份：`_d435_bak`（1,986 行，id/stem/answer/pickable/has_answer）；名单 `_d435_plan.json`
- 入库防线：`qa.py` 新增 **Q21 `stem_has_ans`**（题干尾部=答案值），能截的入库时当场截（sev0 + patch），截不干净的整题拦（sev1），并在 `repair()` 里支持 `has_answer` 改写

## 遗留
- 「填空的空被填上答案」（题干多处出现同一答案）在池 126 条，本轮只标；要处置得挖掉填进去的内容、恢复空格，是另一套改法。
- 答案在题干中间、不是尾部的（`…正确答案为BCD，小明不会做…` 这类题面自述）不算缺陷，未动。
"""

md_path = os.path.join(EXP, f'D435_题干带答案_{STAMP}.md')
open(md_path, 'w', encoding='utf-8').write(MD)

rows = [
    ('你报的题', '#1735042：题干尾部答案已截掉，答案保留、仍在池'),
    ('原卷核对', '同卷两行：空白版 + 带答案版；解析取了带答案那行'),
    ('全库命中', '2,203 条（答案长度≥2 且题干尾部正好是答案）'),
    ('已截断', '1,923 条（在池 1,184）｜复扫命中 0'),
    ('整题拦', '63 条（在池 8）：截完题干剩不到 8 字'),
    ('只标不改', '217 条（在池 126）：粘数字 / 多处已填 / 抄写示范类'),
    ('顺带修', '答案字段是板块标题的：删尾部标题 + 清空答案改待补'),
    ('副作用收口', '15 道回池但残留答案区标题 → 全部重新出池'),
    ('入库防线', 'qa.py 新增 Q21 stem_has_ans：能截当场截，截不净整题拦'),
    ('验收', '在池 664,523→664,515｜txt_bad 在池 0｜Golden 10/10｜基线 0 变化'),
]

W, H = 1180, 900
img = Image.new('RGB', (W, H), '#ffffff')
d = ImageDraw.Draw(img)
fb = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 38)
ft = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 21)
fs = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 19)
fm = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 23)

d.rectangle([0, 0, W, 96], fill='#122b3c')
d.text((40, 26), 'D435 题干里带答案：全库截断', font=fb, fill='#ffffff')
d.text((40, 112), '金老师题库 · 2026-12-15 · 从 #1735042 起，1,148,277 道题逐题扫', font=ft, fill='#5a6b7b')

y = 160
for k, v in rows:
    d.rectangle([36, y, W - 36, y + 58], fill='#f4f7f9')
    d.text((54, y + 17), k, font=fm, fill='#122b3c')
    d.text((300, y + 18), v, font=fs, fill='#22323f')
    y += 62

d.rectangle([36, H - 96, W - 36, H - 24], fill='#fff4e2')
d.text((54, H - 84), '只截「题干尾部正好是答案」这一种；数字粘连、多处已填、抄写示范一律只标不改', font=fs, fill='#8a4b00')
d.text((54, H - 56), '新题入库由 Q21 闸门当场截，截不干净的整题不进池', font=fs, fill='#8a4b00')

png_path = os.path.join(EXP, f'D435_题干带答案_{STAMP}.png')
img.save(png_path)
print(md_path)
print(png_path)
print('池:', pool, '| txt_bad在池:', bad_in_pool, '| manual_block:', mb, '| 样例:', sample)

sec = """

### §D435 题干尾部就是答案（#1735042 起，2026-12-15）
- 成因：原卷 docx 里同一道题出现两行 ——「空白版」和「带答案版」，解析取了带答案那行，答案被当题干正文抽进 stem（例：#1735042 题干尾部多出 `(√(5))/(10)`）。
- 判据：`answer` 归一化（去空白 / 全半角标点 / 去尾标点）后长度 ≥2，且**题干尾部**正好等于这段答案。
- 处置：能安全截断的当场截（题干去掉尾部答案、答案字段与 `has_answer` 不动），截完题干不足 8 字的整题出池；截断在 `qa.py` 的 `repair()` 里带 patch 自动完成。
- 三条护栏（挡下来只标不改，不要绕过）：
  1. 切点前最后一个实字符与答案首字符都是数字/字母 → 从更长数字串里切出来的假命中（`=1.25` 被答案 `25` 命中），不修；
  2. 同一答案在题干出现 ≥2 次 → 属「填空的空被填上答案」另一形态，不按尾部截断处理；
  3. 题干带「抄写 / 照样子 / 用楷书 / 涂一涂」等指令 → 答案常是示范文本，人工判。
- 答案字段本身抽成板块标题（`素养提升我最强`、`五、实践操作`）的：删题干尾部该段 + `answer` 置空 + `has_answer=0`（答案字段是错的，不能留着当答案）。
- 副作用必须复查：题干被截短后，原本因「过长/混答案」出池的题会回池，若尾部仍残留答案区标题（`XX答案`），一律重新 `manual_block` 出池 —— 这类题答案是整卷答案，本来就判不了分。
- 入库防线：`qa.py` 新增 **Q21 `stem_has_ans`**（sev0 带 patch 当场截，sev1 整题拦），`GATE_BLOCK` 收录该 flag。
"""
if '§D435' not in open(RULE, encoding='utf-8').read():
    open(RULE, 'a', encoding='utf-8').write(sec)

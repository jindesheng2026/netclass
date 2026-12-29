# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

EXP = r"E:\jin\netclass\data\export"
RULE = r"E:\jin\netclass\解析规则.md"
STAMP = "2026-12-15"

MD = """# D432 无法自动出卷的题一律出池

## 口径（按你的选择）
只清**题面坏到不能出卷**的题；**无答案的 234,230 题不动**，继续留在池里、卷面灰显「待补答案」（沿用 2026-12-06 撤回「缺答案不进池」的决定）。

## 三类缺陷与处置

| 缺陷 | 数量 | 处置 |
|---|---|---|
| 题型不在 choice/fill/judge/solve（全部是 `multi`） | 2,519 | 4 条干净选项 + 答案是字母 → **转 choice 保留 1,755**；答案不是字母 → **出池 764** |
| 题干说「如图/图中/图示」但题干里没有 【IMG:】 | 2,955 | 出池（原规则的 `images` 非空就放行口子关掉——这些题 images 数组里有图，题干区照样空白） |
| 答案是「略 / 见解析」这类占位词 | 3,402 | 出池（有答案标记但实际无法判分） |

## 关键发现：pickable 是派生字段，重建会复活历史人工出池

`questions.pickable` 由 `pick_rules.cond()` 物化，`tools/build_pickable.py` 全量重算。这次重算后，**177,741 题**从「历史人工出池」状态被规则放回池——因为它们当初是靠手工改 `pickable`，规则里没有对应条件。

处理办法（已落地）：
1. 三条新缺陷写进 `pick_rules.py`（说如图无图 / 答案占位 / 四题型白名单），以后重算不会复活；
2. 把那 177,741 个 id 写进 `manual_block`（规则里本来就有 `NOT EXISTS manual_block` 这一条），表内现有 **184,602** 行；
3. 重跑 `build_pickable.py` 两次，池量稳定停在 **664,523**，证明规则与人工名单已完全覆盖现状。

## 验收
- 在池题：700,372 → **664,523**（净减 35,849，全部属题面坏题；无答案题未动）
- `txt_bad=1` 且在池：**0**
- 141 卷因卷内题全部出池被清出基线（记 `base_pruned.jsonl`）
- Golden 真值 10/10；基线 34,699 卷 **0 卷内容变化**；引擎指纹 `21d5c47a622d` 未变
- 备份：`_d432_pk_bak`（700,372 行的 id/pickable/qtype 快照）、`manual_block` 184,602 行、`_d432_multi_dump.json`

## 以后改池子的规矩
不要再直接 UPDATE pickable：改 `pick_rules.py` 或写 `manual_block`，然后跑 `python tools/build_pickable.py`。否则下一次入库/重算会把手工改动整批抹掉。
"""

md_path = os.path.join(EXP, f"D432_无法出卷出池_{STAMP}.md")
open(md_path, "w", encoding="utf-8").write(MD)

rows = [
    ("口径", "只出题面坏题；无答案 234,230 题保留灰显"),
    ("题型非标准", "2,519 条 multi｜转 choice 保留 1,755｜出池 764"),
    ("说图无图", "2,955 条（如图/图中/图示 但题干无 【IMG:】）→ 出池"),
    ("答案占位", "3,402 条（略 / 见解析）→ 出池"),
    ("规则化", "三条新判据写进 pick_rules.py，重跑 build_pickable 全量"),
    ("踩到的坑", "重算复活历史人工出池 177,741 题"),
    ("修法", "177,741 个 id 写入 manual_block（共 184,602 行）"),
    ("复现验证", "重跑两次 build_pickable，池量稳定 664,523"),
    ("池量变化", "700,372 → 664,523（净减 35,849）"),
    ("验收", "Golden 10/10｜基线 34,699 卷 0 变化｜引擎未变｜141 空卷清出基线"),
]

W, H = 1180, 940
img = Image.new("RGB", (W, H), "#ffffff")
d = ImageDraw.Draw(img)
fb = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 38)
ft = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 21)
fs = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 19)
fm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 24)

d.rectangle([0, 0, W, 96], fill="#122b3c")
d.text((40, 26), "D432 无法自动出卷的题：一律出池", font=fb, fill="#ffffff")
d.text((40, 112), "金老师题库 · 2026-12-15 · 题面坏题清干净，无答案题继续留池灰显", font=ft, fill="#5a6b7b")

y = 160
for k, v in rows:
    d.rectangle([36, y, W - 36, y + 58], fill="#f4f7f9")
    d.text((54, y + 16), k, font=fm, fill="#122b3c")
    d.text((300, y + 18), v, font=fs, fill="#22323f")
    y += 66

d.rectangle([36, H - 72, W - 36, H - 24], fill="#fff4e2")
d.text((54, H - 62), "以后别再直接 UPDATE pickable：改 pick_rules.py 或写 manual_block，再跑 build_pickable.py", font=fs, fill="#8a4b00")

png_path = os.path.join(EXP, f"D432_无法出卷出池_{STAMP}.png")
img.save(png_path)
print(md_path); print(png_path)

sec = """

### §D432 无法自动出卷的题一律出池（2026-12-15）
- 口径：只出「题面坏到不能出卷」的题；**无答案题不出池**（2026-12-06 已按老师要求撤回「缺答案不进池」，仍灰显待补答案）。
- 三条判据（已写进 `pick_rules.py`）：
  1. 题干含「如图/图中/图示」而题干无 `【IMG:` → 出池（原规则里 `images` 非空就放行的口子是错的，images 有图不代表题干插了图）；
  2. `answer` 只有占位词（略/见解析/答案略/无//）→ 出池；
  3. `qtype` 必须是 choice/fill/judge/solve；`multi` 有 4 条干净选项且答案是字母的先转 choice，否则出池。
- **`pickable` 是派生字段**：`pick_rules.cond()` 物化 + `tools/build_pickable.py` 全量重算。任何直接 `UPDATE questions SET pickable=…` 都会被下一次重算抹掉（本批实测复活 177,741 题）。
- 因此手工出池必须落到两处之一：改 `pick_rules.py`，或把 id 写进 `manual_block`（规则含 `NOT EXISTS manual_block` 条件）。
- 重算后必须复跑一次 `build_pickable.py` 并比对池量，稳定即证明规则/名单已覆盖现状（本批两次均为 664,523）。
- 池量变化会引发大量卷签名变化：先 `golden.py snapshot`（会自动清掉卷内无在池题的卷，记 `base_pruned.jsonl`）再 `check`，才是有效验收。
"""
if "§D432" not in open(RULE, encoding="utf-8").read():
    open(RULE, "a", encoding="utf-8").write(sec)

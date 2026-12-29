# -*- coding: utf-8 -*-
"""幂等追加 §66l：七上数学 31 卷入执行记录"""
import re

DOC = r"E:\jin\netclass\解析规则.md"
MARK = "**66l 七上数学 31 卷已入库（2026-12-09 15:44）。**"

TEXT = MARK + """
脚本 `tools/_d8a_apply.py`（默认 dry，`--apply` 才写）；备份 `data/backup/D8A_入库_20261209_154459.json`
（含每卷新 rid、题数、答案数、重复题序号，回滚按 rid 删即可）。结果表 `七上数学_入库结果_20261209.csv`。

- 31/31 卷成功：790 题、710 题带答案（90%）、图片 1,256 张、缺图 0。
- 增量 INSERT，未调用 `save_questions`、未 DELETE 任何库题、未改任何旧题。
- 查重命中 459 题：**照插但不进池**（`pickable=0` + 台账 `dup_in_bank`），卷面完整、自动组卷不会同一题抽两次。
- 原卷对照 cov<0.6 的 101 题：`pickable=0` + `orig_unverified`。两者重叠 50，实际可抽 **280 题**。
- 25 卷属「同名异卷」，资源名追加 `（新增·七上）`；6 卷库内无同名，原名入库。
- 质检与打星已跑：`stem_next_q` 21、`stem_long` 3，790 题全部有 `diff_star`。

**三条实现坑（下次复用）：**
1. `pick_rules.cond()` 默认别名是 `q`，塞进 `UPDATE ... FROM resources AS r` 必须 `PR.cond('questions','r.subject')`，否则报 `no such column: q.stem`。
2. `quality_gate.apply` / `diffscore.apply_rid` 必须传 `row_factory=sqlite3.Row` 的连接，裸 tuple 连接报 `cannot convert dictionary update sequence element #0 to a sequence`。
3. 搬图改名要**一次性 `re.sub` 全量替换**，不能逐条 `str.replace`——新名含旧名做后缀（`d8a<rid>_p<rid>_p1_1.png` 里套着 `p<rid>_p1_1.png`），逐条替换会二次污染。
"""

s = open(DOC, encoding="utf-8").read()
if MARK in s:
    print("already appended")
else:
    if not s.endswith("\n"):
        s += "\n"
    s += "\n" + TEXT + "\n"
    open(DOC, "w", encoding="utf-8").write(s)
    print("appended, lines:", s.count("\n"))

# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
p = r"E:\jin\netclass\题库检测规则.MD"
add = """

## D185 题库搜题：题干关键词搜索（2026-12-06）

**问题**：题库只能按题号 `/q/<id>` 看题，老师想找「摩擦力」「欧姆定律」这类题的某一道，只能翻卷。

**做法**：
1. 先测速再定方案：SQLite 3.45.3、1,040,690 题，`stem LIKE '%摩擦力%'` 全库 0.99 秒，加 `r.subject='物理'` 0.21 秒。**不建 FTS**（中文无分词，收益低、索引体积大）。`question_fp` 只有 `fp,qid` 两列 hash，不能用来搜。
2. `/search`（`q_search`，`teacher_required`）：`kw` ≥2 字、截 30 字；LIKE 前转义 `% _ \\`；可按 `subject`/`grade`（走 `grade_cond`）/`kind`/`sub` 过滤；`COUNT(*)` + `ORDER BY q.id DESC LIMIT 20 OFFSET`；返回命中数、页码、耗时。
3. 高亮：`_hl_stem()` 先截关键词附近 260 字 → `escape` 转义 → 再插 `<mark>`，题干里的尖括号不会被当 HTML；`【IMG:xxx】` 在片段里显示为「［图］」。返回 `Markup` 避免二次转义。
4. `questions(sub)` 建索引（`db.py` 自动建）：细分过滤从 1.41 秒 → 0.02 秒。
5. 结果行：`#题号` / 题型（含细分，如「解答题·作图」）/ 学科 / 年级 / 分值 / 来源卷 + 片段 + 「看这道题」「看原卷」。分页链接带上全部筛选参数。
6. 导航 `base.html` 老师分支加「搜题」。**学员访问 302 回登录**——学员能搜题等于开卷。

**实测**（老师 web_t）：`摩擦力` 5,001 道 1.6 秒；`摩擦力+物理` 4,970 道 0.58 秒；`摩擦力+物理+作图` 284 道 0.03 秒；`欧姆定律+选择题` 118 道 1.1 秒；`欧姆定律 第 3 页` 753 道 38 页正常；单字「摩」给提示不查库；无命中给换词建议；点进 `/q/1988368`、`/q/1835993` 均 200。

**注意**：全库不带条件约 1.5 秒（count + 取页两次全扫），页面上已注明「带学科/细分过滤更快」。
"""
s = io.open(p, encoding="utf-8").read()
io.open(p, "w", encoding="utf-8").write(s.rstrip() + add)
print("done", len(io.open(p, encoding="utf-8").read().splitlines()))

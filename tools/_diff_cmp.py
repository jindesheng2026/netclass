# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
c.row_factory = sqlite3.Row

q = """
SELECT b.diff_star old_s, q.diff_star new_s, COUNT(*) n
FROM _diff_bak b JOIN questions q ON q.id=b.id
GROUP BY 1,2
"""
m = {((r["old_s"] or 0), (r["new_s"] or 0)): r["n"] for r in c.execute(q)}
up = sum(n for (o, w), n in m.items() if w > o)
down = sum(n for (o, w), n in m.items() if w < o)
same = sum(n for (o, w), n in m.items() if w == o)
print("星级 上升 %d / 下降 %d / 不变 %d" % (up, down, same))
print("主要迁移：", sorted([(o, w, n) for (o, w), n in m.items() if o != w], key=lambda x: -x[2])[:8])

print("压轴 改前 %d → 改后 %d" % (c.execute("SELECT SUM(is_final) FROM _diff_bak").fetchone()[0],
                                c.execute("SELECT SUM(is_final) FROM questions").fetchone()[0]))

print("分数变化：", c.execute("""
SELECT ROUND(AVG(q.diff_score-b.diff_score),2) avg_d, ROUND(MAX(q.diff_score-b.diff_score),1) max_up,
       ROUND(MIN(q.diff_score-b.diff_score),1) max_dn, SUM(ABS(q.diff_score-b.diff_score)>0.05) nsame
FROM _diff_bak b JOIN questions q ON q.id=b.id WHERE q.diff_star>0""").fetchone()[:])

# D242 那批（analysis 里曾有考点、被搬进 points）
n = c.execute("SELECT COUNT(*) FROM _diff_bak b JOIN questions q ON q.id=b.id WHERE q.points LIKE '%,%' OR q.points LIKE '[\"%'").fetchone()[0]
row = c.execute("""
SELECT COUNT(*) n, ROUND(AVG(q.diff_score-b.diff_score),2) avg, ROUND(MAX(q.diff_score-b.diff_score),1) mx
FROM _diff_bak b JOIN questions q ON q.id=b.id
WHERE q.points LIKE '%,%'""").fetchone()
print("多标签题 %d：分数平均变化 %s，最大 %s" % (row["n"], row["avg"], row["mx"]))

for qid in (366240, 1587515, 1427778):
    r = c.execute("SELECT b.diff_score o, q.diff_score n, b.diff_star os_, q.diff_star ns_, q.points p FROM _diff_bak b JOIN questions q ON q.id=b.id WHERE q.id=?", (qid,)).fetchone()
    if r:
        print("#%d %.1f→%.1f  星%s→%s  points=%s" % (qid, r["o"], r["n"], r["os_"], r["ns_"], (r["p"] or "")[:60]))
c.close()

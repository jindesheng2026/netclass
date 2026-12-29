# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
for lo, hi in ((0.5, 2), (2, 5), (5, 10), (10, 999)):
    n = c.execute("""SELECT COUNT(*) FROM _diff_bak b JOIN questions q ON q.id=b.id
                     WHERE b.diff_score IS NOT NULL AND (b.diff_score-q.diff_score)>=? AND (b.diff_score-q.diff_score)<?""",
                  (lo, hi)).fetchone()[0]
    print("降 %s–%s 分：%d 题" % (lo, hi, n))
for lo, hi in ((0.5, 2), (2, 5), (5, 10)):
    n = c.execute("""SELECT COUNT(*) FROM _diff_bak b JOIN questions q ON q.id=b.id
                     WHERE b.diff_score IS NOT NULL AND (q.diff_score-b.diff_score)>=? AND (q.diff_score-b.diff_score)<?""",
                  (lo, hi)).fetchone()[0]
    print("升 %s–%s 分：%d 题" % (lo, hi, n))
n = c.execute("""SELECT COUNT(*) FROM _diff_bak b JOIN questions q ON q.id=b.id
                 WHERE b.diff_score IS NOT NULL AND (q.diff_score-b.diff_score)>=10""").fetchone()[0]
print("升 ≥10 分：%d 题" % n)
c.close()

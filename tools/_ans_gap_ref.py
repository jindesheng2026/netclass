# -*- coding: utf-8 -*-
"""诊断：ans=0 卷的类型与历史引用，决定"只补答案"还是"整卷重入" """
import sqlite3, sys, json
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("ans=0 按状态:", c.execute("""SELECT parse_status, COUNT(*),
   SUM(CASE WHEN question_count>0 THEN 1 ELSE 0 END) FROM resources
   WHERE COALESCE(answer_count,0)=0 GROUP BY 1""").fetchall())
tabs = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")]
ref = []
for t in tabs:
    cols = [r[1] for r in c.execute("PRAGMA table_info(%s)" % t)]
    if any('question_ids' in x or x == 'qids' for x in cols):
        ref.append((t, [x for x in cols if 'question_ids' in x or x == 'qids']))
print("存题号数组的表:", ref)
for t, cols in ref:
    for col in cols:
        n = c.execute("SELECT COUNT(*) FROM %s WHERE COALESCE(%s,'')<>''" % (t, col)).fetchone()[0]
        print("  %s.%s 非空 %d 行" % (t, col, n))

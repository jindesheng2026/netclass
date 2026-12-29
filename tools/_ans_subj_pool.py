# -*- coding: utf-8 -*-
"""四科可出卷题量（小学+初中），补答案前后对比口径：现在能抽多少"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("科目  学段   可抽且带答案题")
for row in c.execute("""
SELECT r.subject, COALESCE(trim(r.stage),'(未标)') st, COUNT(*) n
FROM questions q JOIN resources r ON r.id=q.resource_id
WHERE q.pickable=1 AND q.has_answer=1
  AND COALESCE(r.internal_only,0)=0 AND COALESCE(trim(r.dup_of),'')=''
  AND r.subject IN ('英语','语文','生物','地理')
GROUP BY 1,2 ORDER BY 1,3 DESC"""):
    print("  %s  %s  %d" % tuple(row))
print()
print("四科合计可抽且带答案:",
      c.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
      WHERE q.pickable=1 AND q.has_answer=1 AND COALESCE(r.internal_only,0)=0
        AND COALESCE(trim(r.dup_of),'')='' AND r.subject IN ('英语','语文','生物','地理')""").fetchone()[0])

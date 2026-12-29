# -*- coding: utf-8 -*-
import sqlite3, sys, os
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
cols = [r[1] for r in c.execute("PRAGMA table_info(resources)")]
print("resources 列:", cols)
print("有 text_len 的分状态:", c.execute("SELECT parse_status, COUNT(*), SUM(CASE WHEN COALESCE(text_len,0)>0 THEN 1 ELSE 0 END) FROM resources GROUP BY 1").fetchall())
print("parsed 卷答案覆盖率分布:")
for row in c.execute("""SELECT CASE WHEN question_count=0 THEN 'q=0'
   WHEN COALESCE(answer_count,0)=0 THEN 'ans=0'
   WHEN answer_count*1.0/question_count<0.2 THEN '<20%'
   WHEN answer_count*1.0/question_count<0.5 THEN '20-50%'
   WHEN answer_count*1.0/question_count<0.9 THEN '50-90%'
   ELSE '>=90%' END k, COUNT(*) FROM resources WHERE parse_status IN ('parsed','noanswer') GROUP BY 1"""):
    print("  ", row)
print("按学科 ans=0 卷数 top:")
for row in c.execute("""SELECT subject, COUNT(*) FROM resources WHERE parse_status IN ('parsed','noanswer') AND COALESCE(answer_count,0)=0 GROUP BY 1 ORDER BY 2 DESC LIMIT 12"""):
    print("  ", row)
print("文本缓存目录:", [d for d in os.listdir(r"E:\jin\netclass\data") if os.path.isdir(os.path.join(r"E:\jin\netclass\data", d))])

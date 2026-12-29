# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
print("== 卷级：全无答案的卷（question_count>0 且 answer_count=0）==")
for row in c.execute("""
SELECT subject, COUNT(*) n, SUM(question_count) qn
FROM resources
WHERE parse_status IN ('parsed','noanswer','visual') AND question_count>0 AND COALESCE(answer_count,0)=0
GROUP BY 1 ORDER BY n DESC"""):
    print(f"  {row['subject'] or '(空)':6} 卷 {row['n']:6}  题 {row['qn']:7}")
tot = c.execute("SELECT COUNT(*), SUM(question_count) FROM resources WHERE parse_status IN ('parsed','noanswer','visual') AND question_count>0 AND COALESCE(answer_count,0)=0").fetchone()
print("  合计:", tot[0], "卷", tot[1], "题")

print()
print("== 对照：答案覆盖率低（0<answer_count/question_count<0.5）==")
row = c.execute("""SELECT COUNT(*), SUM(question_count) FROM resources
WHERE parse_status IN ('parsed','noanswer','visual') AND question_count>0
  AND answer_count>0 AND 1.0*answer_count/question_count < 0.5""").fetchone()
print("  ", row[0], "卷", row[1], "题")

print()
print("== src_noans 标记 ==")
print(c.execute("SELECT src_noans, COUNT(*) FROM resources GROUP BY 1").fetchall())

print()
print("== 卷级答案覆盖率分布 ==")
for row in c.execute("""
SELECT CASE WHEN answer_count=0 THEN '0' WHEN 1.0*answer_count/question_count<0.3 THEN '0-30%'
            WHEN 1.0*answer_count/question_count<0.6 THEN '30-60%'
            WHEN 1.0*answer_count/question_count<0.9 THEN '60-90%' ELSE '90-100%' END seg,
       COUNT(*) n, SUM(question_count) qn
FROM resources WHERE parse_status IN ('parsed','noanswer','visual') AND question_count>0
GROUP BY 1 ORDER BY 1"""):
    print(f"  {row['seg']:8} 卷 {row['n']:6} 题 {row['qn']:8}")

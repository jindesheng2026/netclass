# -*- coding: utf-8 -*-
"""先看库里题数偏低的规模分布，决定欠切扫描的候选池。"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
q = lambda s: c.execute(s).fetchall()
print("状态×题数分档:")
for r in q("""SELECT parse_status,
        CASE WHEN question_count=0 THEN '0'
             WHEN question_count<=5 THEN '1-5'
             WHEN question_count<=10 THEN '6-10'
             WHEN question_count<=20 THEN '11-20'
             ELSE '20+' END k, COUNT(*)
      FROM resources GROUP BY 1,2 ORDER BY 1,2"""):
    print("  ", tuple(r))
print()
print("题数<=5 且 parsed/noanswer 总数:", q("SELECT COUNT(*) FROM resources WHERE parse_status IN ('parsed','noanswer') AND question_count<=5")[0][0])
print("其中题数=0:", q("SELECT COUNT(*) FROM resources WHERE parse_status IN ('parsed','noanswer') AND question_count=0")[0][0])
print("题数1-5:", q("SELECT COUNT(*) FROM resources WHERE parse_status IN ('parsed','noanswer') AND question_count BETWEEN 1 AND 5")[0][0])
print("题数6-10:", q("SELECT COUNT(*) FROM resources WHERE parse_status IN ('parsed','noanswer') AND question_count BETWEEN 6 AND 10")[0][0])

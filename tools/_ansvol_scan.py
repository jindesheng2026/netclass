# -*- coding: utf-8 -*-
"""统计：文件名叫「答案」的卷有多少是纯答案文件（题目极少、答案段完整）。"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
q = lambda s: c.execute(s).fetchall()
print("状态分布(名字含答案):", [tuple(x) for x in q(
    "SELECT parse_status,COUNT(*) FROM resources WHERE (name LIKE '%答案%' OR name LIKE '%解析版%' OR name LIKE '%全解%') AND parse_status IN ('parsed','noanswer') GROUP BY 1")])
print("其中题数<=5 的卷:", q(
    "SELECT COUNT(*) FROM resources WHERE (name LIKE '%答案%' OR name LIKE '%解析版%' OR name LIKE '%全解%') "
    "AND parse_status IN ('parsed','noanswer') AND question_count<=5")[0][0])
print("题数<=5 且 有答案行数分布:", [tuple(x) for x in q(
    "SELECT CASE WHEN answer_count=0 THEN '0' WHEN answer_count<=10 THEN '1-10' WHEN answer_count<=50 THEN '11-50' ELSE '50+' END k,COUNT(*) FROM resources "
    "WHERE (name LIKE '%答案%' OR name LIKE '%解析版%' OR name LIKE '%全解%') AND parse_status IN ('parsed','noanswer') AND question_count<=5 GROUP BY 1")])
for x in q("SELECT id,name,question_count,answer_count,subject FROM resources WHERE (name LIKE '%答案%' OR name LIKE '%解析版%' OR name LIKE '%全解%') "
           "AND parse_status IN ('parsed','noanswer') AND question_count<=5 AND answer_count>=10 ORDER BY answer_count DESC LIMIT 8"):
    print(" ", tuple(x))

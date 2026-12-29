# -*- coding: utf-8 -*-
"""第2步：非选择题答案被错填成 A–E 的分布"""
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
LETTER = ("trim(coalesce(answer,''))<>'' AND "
          "replace(replace(replace(replace(replace(upper(trim(answer)),'A',''),'B',''),'C',''),'D',''),'E','')=''")
W = "q.qtype IN ('solve','fill','judge') AND COALESCE(q.has_answer,0)=1 AND " + LETTER
n = con.execute("select count(*) from questions q where " + W).fetchone()[0]
nv = con.execute("select count(distinct resource_id) from questions q where " + W).fetchone()[0]
print("非选择题纯字母答案：%d 题 / %d 卷" % (n, nv))
print("\n按题型：")
for r in con.execute("select qtype, count(*) c from questions q where " + W + " group by qtype"):
    print("  %-6s %d" % (r['qtype'], r['c']))
print("\n按答案字母：")
for r in con.execute("select upper(trim(answer)) a, count(*) c from questions q where " + W + " group by a order by c desc limit 12"):
    print("  %-5s %d" % (r['a'], r['c']))
print("\n解析是否有内容：")
r = con.execute("select sum(case when trim(coalesce(analysis,''))<>'' then 1 else 0 end) has_ana, count(*) n from questions q where " + W).fetchone()
print("  解析非空 %d / %d" % (r['has_ana'], r['n']))
print("\n--- 抽 3 卷看序列")
for rid, in con.execute("select resource_id from questions q where " + W + " group by resource_id order by count(*) desc limit 3"):
    print("\n卷 %s:" % rid)
    for r in con.execute("select id,seq,qtype,upper(trim(answer)) a,substr(stem,1,50) s from questions q where resource_id=? order by seq limit 12", (rid,)):
        print("   #%s 第%s题 %-6s 答案=%s ｜ %s" % (r['id'], r['seq'], r['qtype'], r['a'], r['s'].replace("\n"," ")))
con.close()

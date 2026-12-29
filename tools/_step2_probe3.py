# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
LETTER = ("trim(coalesce(q.answer,''))<>'' AND "
          "replace(replace(replace(replace(replace(upper(trim(q.answer)),'A',''),'B',''),'C',''),'D',''),'E','')=''")
HAS_OPT = ("((instr(q.stem,'A．')>0 OR instr(q.stem,'A.')>0 OR instr(q.stem,'A、')>0 OR instr(q.stem,'A:')>0)"
           " AND (instr(q.stem,'B．')>0 OR instr(q.stem,'B.')>0 OR instr(q.stem,'B、')>0 OR instr(q.stem,'B:')>0))")
BASE = "q.qtype IN ('solve','fill','judge') AND COALESCE(q.has_answer,0)=1 AND " + LETTER
def cnt(extra):
    return con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and %s" % (BASE, extra)).fetchone()[0]
print("① solve 纯字母：", cnt("q.qtype='solve'"))
print("② fill 纯字母 且 题干有选项痕迹：", cnt("q.qtype='fill' AND " + HAS_OPT))
print("③ fill 纯字母 且 题干无选项痕迹：", cnt("q.qtype='fill' AND NOT " + HAS_OPT))
print("④ judge 纯字母：", cnt("q.qtype='judge'"))
print("② 按学科：")
for r in con.execute("select coalesce(r.subject,'未标') s,count(*) c from questions q join resources r on r.id=q.resource_id where %s and q.qtype='fill' and %s group by s order by c desc" % (BASE, HAS_OPT)):
    print("    %-4s %d" % (r['s'], r['c']))
print("\n--- ③ 无选项痕迹抽样 6 条")
for r in con.execute("select q.id,r.subject s,q.qtype,upper(trim(q.answer)) a,substr(q.stem,1,80) st from questions q join resources r on r.id=q.resource_id where %s and q.qtype='fill' and NOT %s limit 6" % (BASE, HAS_OPT)):
    print("  #%s %s %s 答案=%s ｜ %s" % (r['id'], r['s'], r['qtype'], r['a'], r['st'].replace("\n"," ")))
print("\n--- ② 有选项痕迹抽样 6 条")
for r in con.execute("select q.id,r.subject s,upper(trim(q.answer)) a,substr(q.stem,1,90) st from questions q join resources r on r.id=q.resource_id where %s and q.qtype='fill' and %s limit 6" % (BASE, HAS_OPT)):
    print("  #%s %s 答案=%s ｜ %s" % (r['id'], r['s'], r['a'], r['st'].replace("\n"," ")))
print("\n--- ① solve 抽样 4 条")
for r in con.execute("select q.id,r.subject s,upper(trim(q.answer)) a,substr(q.stem,1,70) st from questions q join resources r on r.id=q.resource_id where %s and q.qtype='solve' and r.subject='数学' limit 4" % BASE):
    print("  #%s %s 答案=%s ｜ %s" % (r['id'], r['s'], r['a'], r['st'].replace("\n"," ")))
con.close()

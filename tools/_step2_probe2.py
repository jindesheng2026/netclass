# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
LETTER = ("trim(coalesce(q.answer,''))<>'' AND "
          "replace(replace(replace(replace(replace(upper(trim(q.answer)),'A',''),'B',''),'C',''),'D',''),'E','')=''")
W = "q.qtype IN ('solve','fill','judge') AND COALESCE(q.has_answer,0)=1 AND " + LETTER
print("学科 ｜ 题型 ｜ 题数")
for r in con.execute("""select coalesce(r.subject,'未标') s, q.qtype t, count(*) c
  from questions q join resources r on r.id=q.resource_id where %s group by s,t order by c desc""" % W):
    print("  %-4s %-6s %6d" % (r['s'], r['t'], r['c']))
print("\n--- 数学 solve/fill 抽样（8 条）")
W2 = W + " AND r.subject='数学'"
for r in con.execute("select q.id,q.qtype,upper(trim(q.answer)) a,substr(q.stem,1,70) s,substr(coalesce(q.analysis,''),1,50) an from questions q join resources r on r.id=q.resource_id where %s limit 8" % W2):
    print("  #%s %-6s 答案=%s ｜ %s ｜ 解析:%s" % (r['id'], r['qtype'], r['a'], r['s'].replace("\n"," "), r['an'].replace("\n"," ")))
print("\n--- 数学 fill 里含「选择」「填字母」字样的有多少（真该是字母的）")
n = con.execute("""select count(*) from questions q join resources r on r.id=q.resource_id where %s
  and (instr(q.stem,'填字母')>0 or instr(q.stem,'选项')>0)""" % W2).fetchone()[0]
print("  ", n)
con.close()

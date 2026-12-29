# -*- coding: utf-8 -*-
import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
w = " and ".join(pick_rules.QUERY_WHERE)
n = con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='数学' and " + w).fetchone()[0]
a = con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.has_answer=1 and " + w).fetchone()[0]
print("\n数学可抽 %d ｜ 其中带答案 %d (%.1f%%)" % (n, a, 100.0*a/n))
# 新写答案里 choice 是文字的有多少（会被判据挡在池外）
L = ("trim(coalesce(q.answer,''))<>'' AND replace(replace(replace(replace(replace(upper(trim(q.answer)),'A',''),'B',''),'C',''),'D',''),'E','')<>''")
c = con.execute("select count(*) from questions q where q.qtype='choice' and coalesce(q.pickable,0)=0 and " + L).fetchone()[0]
print("choice 题答案非 A-E 且已出池：", c)
print("\n数学按答案状态：")
for r in con.execute("""select case when trim(coalesce(answer,''))='' then '无答案' else '有答案' end k,
  count(*) c, sum(pickable) p from questions q join resources r on r.id=q.resource_id where r.subject='数学' group by k"""):
    print("  %-6s %7d ｜ 可组卷 %7d" % (r['k'], r['c'], r['p'] or 0))
con.close()

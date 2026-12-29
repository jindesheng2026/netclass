# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
W = "from questions q join resources r on r.id=q.resource_id where r.subject=%s"
print("--- 非选择题却给出 A–E 单字母答案")
for qt in ('solve','fill','judge','multi'):
    n = con.execute("select count(*) " + (W % "'数学'") + " and q.qtype=? and upper(trim(coalesce(q.answer,''))) in ('A','B','C','D','E')", (qt,)).fetchone()[0]
    t = con.execute("select count(*) " + (W % "'数学'") + " and q.qtype=?", (qt,)).fetchone()[0]
    print("   %-6s %7d / %7d  (%.1f%%)" % (qt, n, t, 100.0*n/max(t,1)))
print("\n--- 这些题集中的卷 Top10")
for r in con.execute("""select r.id, count(*) n, coalesce(r.name,'') nm from questions q join resources r on r.id=q.resource_id
 where r.subject='数学' and q.qtype in ('solve','fill','judge')
 and upper(trim(coalesce(q.answer,''))) in ('A','B','C','D','E')
 group by r.id order by n desc limit 10"""):
    print("   卷%s  %4d 题  %s" % (r[0], r[1], (r[2] or '')[:60]))
print("\n--- 涉及卷数")
print("   %d 卷" % con.execute("""select count(distinct r.id) from questions q join resources r on r.id=q.resource_id
 where r.subject='数学' and q.qtype in ('solve','fill','judge')
 and upper(trim(coalesce(q.answer,''))) in ('A','B','C','D','E')""").fetchone()[0])
print("\n--- 选择题答案为空的（choice）")
print("   %d 题" % con.execute("select count(*) " + (W % "'数学'") + " and q.qtype='choice' and coalesce(trim(q.answer),'')=''").fetchone()[0])
print("\n--- 数学题 pickable=1 且答案空且解析空（组卷也批不了）")
print("   %d 题" % con.execute("select count(*) " + (W % "'数学'") + " and q.pickable=1 and coalesce(trim(q.answer),'')='' and length(coalesce(q.analysis,''))<=10").fetchone()[0])
con.close()

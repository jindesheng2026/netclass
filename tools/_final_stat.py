# -*- coding: utf-8 -*-
import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
w = " and ".join(pick_rules.QUERY_WHERE)
for sub in ('数学','物理','化学'):
    n = con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject=? and " + w, (sub,)).fetchone()[0]
    a = con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject=? and q.has_answer=1 and " + w, (sub,)).fetchone()[0]
    k = con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject=? and coalesce(q.kp,'')<>'' and " + w, (sub,)).fetchone()[0]
    print("%s 实际可抽 %6d 题 ｜ 带答案 %6d ｜ 带知识点 %6d" % (sub, n, a, k))
con.close()

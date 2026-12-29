# -*- coding: utf-8 -*-
import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
import pick_rules
c = sqlite3.connect(r"data\app.db"); c.row_factory = sqlite3.Row
stg = pick_rules.stage_where(pick_rules.DEFAULT_STAGES) or "1=1"
W = (" q.pickable=1 and COALESCE(r.internal_only,0)=0 and COALESCE(trim(r.dup_of),'')='' and " + stg + " ")
r0 = c.execute("select count(*) c, count(distinct q.resource_id) d from questions q join resources r on r.id=q.resource_id where"
               + W + "and NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)").fetchone()
print("池内题 %d ｜ 可考卷 %d" % (r0['c'], r0['d']))
print("按学科：")
for row in c.execute("select COALESCE(NULLIF(trim(r.subject),''),'未标') s, count(*) c from questions q "
                     "join resources r on r.id=q.resource_id where" + W + "group by s order by c desc"):
    print("   %-4s %8d" % (row['s'], row['c']))
n = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where"
              + W + "and COALESCE(q.has_answer,0)=0").fetchone()[0]
print("池内缺答案题:", n)

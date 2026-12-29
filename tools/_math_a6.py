# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
BASE = """from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=0
 and coalesce(trim(r.dup_of),'')='' and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
 and coalesce(trim(r.stage),'') in ('小学','初中')
 and coalesce((select count(*) from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1),0)=0"""
COND = pick_rules.cond('q','r.subject')
n1 = con.execute("select count(*) " + BASE).fetchone()[0]
n2 = con.execute("select count(*) " + BASE + " and (" + COND + ")").fetchone()[0]
print("资源层全过但 pickable=0：%d" % n1)
print("其中按完整 pick_rules 也过：%d  （回填滞后）" % n2)
print("\n按学科=%s 分布:" % '数学')
for r in con.execute("select coalesce(nullif(trim(r.grade),''),'(空)') g, count(*) n " + BASE + " and (" + COND + ") group by g order by n desc"):
    print("   %-8s %7d" % (r[0], r[1]))
print("\n按卷分类:")
for r in con.execute("select coalesce(nullif(trim(r.category),''),'(空)') c, count(distinct r.id) v, count(*) n " + BASE + " and (" + COND + ") group by c order by n desc"):
    print("   %-10s %6d 卷  %7d 题" % (r[0], r[1], r[2]))
print("\n--- 抽样 8 道")
for r in con.execute("select q.id,q.qtype,substr(q.stem,1,90) s,q.answer,q.images, length(coalesce(q.analysis,'')) la " + BASE + " and (" + COND + ") order by random() limit 8"):
    print("   #%s [%s] %s" % (r[0], r[1], (r[2] or '').replace(chr(10),' ')))
    print("        答案:%s 图:%s 解析字数:%d" % ((r[3] or '(空)')[:20], (r[4] or '[]')[:24], r[5]))
# pickable=1 但规则不过的
BASE2 = BASE.replace("r.subject='数学' and q.pickable=0", "r.subject='数学' and q.pickable=1")
n3 = con.execute("select count(*) " + BASE2).fetchone()[0]
n4 = con.execute("select count(*) " + BASE2 + " and not (" + COND + ")").fetchone()[0]
print("\npickable=1 且资源层过：%d，其中按现行规则不过：%d" % (n3, n4))
con.close()

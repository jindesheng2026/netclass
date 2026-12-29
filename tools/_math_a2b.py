# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
B = "from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=0"
tot = con.execute("select count(*) " + B).fetchone()[0]
def c(sql): return con.execute("select count(*) " + B + " and " + sql).fetchone()[0]
cats = [
 ("重复卷 dup_of 非空", "coalesce(trim(r.dup_of),'')<>''"),
 ("内部资料 internal_only", "coalesce(r.internal_only,0)=1"),
 ("教辅类 category=教辅", "coalesce(r.category,'')='教辅'"),
 ("学段高中", "coalesce(trim(r.stage),'') in ('高中','高一','高二','高三')"),
 ("学段为空", "coalesce(trim(r.stage),'')=''"),
 ("卷级屏蔽 pool_block", "coalesce((select count(*) from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1),0)>0"),
]
rem = "1=1"; out=[]
for name, cond in cats:
    n = con.execute("select count(*) " + B + " and (" + rem + ") and coalesce((" + cond + "),0)=1").fetchone()[0]
    out.append((name,n)); rem += " and coalesce((" + cond + "),0)=0"
rest = con.execute("select count(*) " + B + " and (" + rem + ")").fetchone()[0]
out.append(("资源层全过、题级判据不过", rest))
print("pickable=0 数学题 %d" % tot)
for name,n in out: print("   %-28s %8d  %5.1f%%" % (name, n, 100.0*n/tot))
print("   %-28s %8d" % ("合计", sum(x[1] for x in out)))

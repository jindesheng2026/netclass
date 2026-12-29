# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
def q(s): return c.execute(s).fetchone()[0]
print("total:", q("select count(*) from questions"))
print("opts_bad:", q("select count(*) from questions where coalesce(opts_bad,0)=1"))
print("在池:", q("""select count(*) from questions q join resources r on q.resource_id=r.id
 where has_answer=1 and pickable=1 and is_final=1 and r.dup_of is null and coalesce(q.opts_bad,0)=0"""))
print("has_answer=0:", q("select count(*) from questions where has_answer=0"))
# 本轮九题+同伪题复核
for i in (1924192,1896569,1839234,2112066,1876826,2259555,2259493,2259571,2147359,1869262):
    r=c.execute("select id,qtype,has_answer,pickable,is_final,opts_bad from questions where id=?",(i,)).fetchone()
    print(r)

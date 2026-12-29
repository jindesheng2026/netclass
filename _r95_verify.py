# -*- coding: utf-8 -*-
import sqlite3, sys, os
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import pick_rules
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
def q(s): return cur.execute(s).fetchone()[0]
print("total",q("SELECT COUNT(*) FROM questions"))
print("opts_bad=1",q("SELECT COUNT(*) FROM questions WHERE opts_bad=1"))
print("pick=1",q("SELECT COUNT(*) FROM questions WHERE pickable=1"))
print("在池",q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
  WHERE q.has_answer=1 AND q.pickable=1 AND q.is_final=1 AND r.dup_of IS NULL AND COALESCE(q.opts_bad,0)=0"""))
cond=pick_rules.cond("q","r.subject")
res_ok=("COALESCE(r.internal_only,0)=0 AND COALESCE(trim(r.dup_of),'')='' "
        "AND NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)")
for i in ["1247533","1036556","1927497","2102431"]:
    r=cur.execute("SELECT opts_bad,pickable,is_final,txt_reason FROM questions WHERE id=?",(i,)).fetchone()
    ok=cur.execute("""SELECT (CASE WHEN (%s) AND (%s) THEN 1 ELSE 0 END) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?"""%(cond,res_ok),(i,)).fetchone()[0]
    print(f"#{i} opts={r['opts_bad']} pick={r['pickable']} final={r['is_final']} reason='{r['txt_reason']}' 完整规则判={ok}")
con.close()

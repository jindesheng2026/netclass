# -*- coding: utf-8 -*-
import sqlite3, sys, os
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import pick_rules
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ids=["1247533","1036556","1927497","2102431"]
cond=pick_rules.cond("q","r.subject")
for i in ids:
    r=cur.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.has_answer,q.opts_bad,q.cond_bad,
        q.txt_bad,q.pickable,r.subject rsub,r.internal_only,r.dup_of,r.category,r.stage,r.quality
        FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    row=cur.execute("SELECT (CASE WHEN (%s) THEN 1 ELSE 0 END) ok FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?"%cond,(i,)).fetchone()
    pb=cur.execute("SELECT COUNT(*) n FROM pool_block pb WHERE pb.rid=? AND COALESCE(pb.active,1)=1",(r["resource_id"],)).fetchone()
    print(f"#{r['id']} rid={r['resource_id']} rsub={r['rsub']} internal={r['internal_only']} dup='{r['dup_of']}' cat={r['category']} stage={r['stage']} pb={pb['n']}")
    print(f"   qtype={r['qtype']} ha={r['has_answer']} ans={r['answer']} opts={r['opts_bad']} cond={r['cond_bad']} txt='{r['txt_bad']}' pick={r['pickable']} 规则判={row['ok']}")
con.close()

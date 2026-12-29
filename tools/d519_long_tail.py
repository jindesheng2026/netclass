# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
longs=[]; tails=[]
for r in rows:
    q={"id":r["id"],"rid":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"] or "","options":r["options"] or "","answer":r["answer"] or "",
       "analysis":r["analysis"] or "","images":r["images"] or ""}
    flags={f[0]:f for f in qa.check_q(q)}
    if "stem_long" in flags:
        flags2=[f[0] for f in qa.check_q(q)]
        longs.append((r["id"],r["resource_id"],r["qtype"],len(qa._flat(q["stem"])),"next_q" in flags2,r["stem"][-50:].replace("\n"," ")))
    if "stem_tail_open" in flags:
        tails.append((r["id"],r["resource_id"],r["qtype"],r["stem"][-40:].replace("\n"," ")))
print("stem_long:",len(longs)," 题型:",collections.Counter(x[2] for x in longs))
print("长度档:",collections.Counter("%d"%(x[3]//200*200) for x in longs))
print("命中next_q:",sum(x[4] for x in longs))
print("\n样例:")
for x in longs[:12]: print("  #%d rid=%s [%s] 字=%d nq=%d 尾:%s"%x)
print("\nstem_tail_open:",len(tails))
for x in tails: print("  #%d rid=%s [%s] 尾:%s"%x)
con.close()

# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()

qid=2194487
r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
print("=== #%d ==="%qid)
if r:
    print("rid=%s seq=%s qtype=%s pickable=%s"%(r["resource_id"],r["seq"],r["qtype"],r["pickable"]))
    print("stem:",nz(r["stem"])[:120].replace("\n"," "))
    print("answer:",repr(nz(r["answer"])[:60]))
    print("analysis:",nz(r["analysis"])[:120].replace("\n"," "))
    print("options:",nz(r["options"])[:60])
    rid=r["resource_id"]
else:
    print("  不存在")
    rid=None

if rid:
    print("\n=== 同卷 rid=%s 全部在池/池外 ==="%rid)
    for x in con.execute("SELECT id,seq,qtype,pickable,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq,id",(rid,)):
        print("  #%d seq=%s [%s] pool=%s 答:%s"%(x["id"],x["seq"],x["qtype"],x["pickable"],nz(x["answer"])[:14]))
        print("      干:",nz(x["stem"])[:46].replace("\n"," "))
        print("      析:",nz(x["analysis"])[:46].replace("\n"," "))
    print("\n=== 该卷 flag ===")
    for f in con.execute("SELECT qid,flag,sev,active,detail FROM quality_flags WHERE rid=?",(rid,)):
        print("  #%d %s sev=%d active=%s %s"%(f["qid"],f["flag"],f["sev"],f["active"],(f["detail"] or "")[:40]))
con.close()

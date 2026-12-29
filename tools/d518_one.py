# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
qid=int(sys.argv[1]) if len(sys.argv)>1 else 1930109
r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
if not r:
    print("缺题",qid); con.close(); sys.exit()
print("=== #%d rid=%s seq=%s [%s] pool=%s ==="%(r["id"],r["resource_id"],r["seq"],r["qtype"],r["pickable"]))
print("题干:",nz(r["stem"]))
print("答案:",repr(nz(r["answer"])))
print("解析:",nz(r["analysis"]))
print("选项:",nz(r["options"])[:100])
rid=r["resource_id"]
print("\n=== 同卷 rid=%s ==="%rid)
for x in con.execute("SELECT id,seq,qtype,pickable,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq,id",(rid,)):
    print("  #%d seq=%s [%s] pool=%s 答:%s"%(x["id"],x["seq"],x["qtype"],x["pickable"],nz(x["answer"])[:16]))
    print("      干:",nz(x["stem"])[:50].replace("\n"," "))
    print("      析:",nz(x["analysis"])[:50].replace("\n"," "))
con.close()

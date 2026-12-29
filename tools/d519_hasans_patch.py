# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in (1202729,1196197):
    r=con.execute("SELECT * FROM questions WHERE id=?",(i,)).fetchone()
    q={"id":r["id"],"rid":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"] or "","options":r["options"] or "","answer":r["answer"] or "",
       "analysis":r["analysis"] or "","images":r["images"] or ""}
    res=[x for x in qa.check_q(q) if x[0]=="stem_has_ans"]
    print("\n#%d"%i)
    for flag,sev,d in res:
        print(" sev=%s detail=%s"%(sev,d["detail"] if isinstance(d,dict) else d))
        if isinstance(d,dict) and d.get("patch"):
            print(" patch=",json.dumps(d["patch"],ensure_ascii=False))
            print(" 新stem:",d["patch"].get("stem"))
con.close()

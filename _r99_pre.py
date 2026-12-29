# -*- coding: utf-8 -*-
import sqlite3, os, json
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
IDS=["1843835","2152776","1872063","1842114","1846369","1842510","1843512","2105465","2104615"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
# 范本：随机一道正常 choice
v=cur.execute("SELECT id,options FROM questions WHERE qtype='choice' AND options LIKE '%\"A%' LIMIT 1").fetchone()
print("范本 #",(v["id"] if v else None),(v["options"] if v else None))
for i in IDS:
    r=cur.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
        has_answer,opts_bad,pickable,is_final,txt_bad FROM questions WHERE id=?""",(i,)).fetchone()
    print("="*95)
    if not r: print(f"#{i} 缺"); continue
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ha={r['has_answer']} opts_bad={r['opts_bad']} pick={r['pickable']} fin={r['is_final']} txt_bad={r['txt_bad']!r}")
    print("STEM:",repr(r["stem"]))
    print("OPT :",repr(r["options"]))
    print("ANS :",repr(r["answer"]))
    print("ANA :",repr((r["analysis"] or "")[:500]))
    print("IMG :",repr(r["images"]))
con.close()

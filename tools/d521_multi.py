# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in [179206,179238,179786,832195,832214]:
    r=con.execute("SELECT id,resource_id,options,answer,stem FROM questions WHERE id=?",(i,)).fetchone()
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    ans=re.sub(u"[^A-D]","",r["answer"] or "")
    letters=set(ans)
    opt_l=[chr(65+k) for k in range(len(v))]
    ok = letters<=set(opt_l) and len(v)>=2
    print(" #%d opts=%d 答:%s 字母集%s 对应选项:%s"%(r["id"],len(v),r["answer"],sorted(letters),ok))
    print("    干:",(r["stem"] or "").replace("\n"," ")[:40])
con.close()

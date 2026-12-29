# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
pairs=[(2194480,2194489),(1938699,2194485),(1938701,2194486),(1938711,2194490),(1938702,2194488)]
for a,b in pairs:
    qa=con.execute("SELECT * FROM questions WHERE id=?",(a,)).fetchone()
    qb=con.execute("SELECT * FROM questions WHERE id=?",(b,)).fetchone()
    if not qa or not qb: print("缺",a,b); continue
    sa=qa["stem"] or ""; sb=qb["stem"] or ""
    oa=qa["options"] or ""; ob=qb["options"] or ""
    same=sa.replace(" ","").replace("\n","")==sb.replace(" ","").replace("\n","") and oa.replace(" ","").replace("\n","")==ob.replace(" ","").replace("\n","")
    print("\n#%d(池%d) vs #%d(池%d) 同题=%s"%(a,qa["pickable"],b,qb["pickable"],same))
    print("  A答:[%s] 析长=%d"%((qa["answer"] or "")[:20],len(qa["analysis"] or "")))
    print("  B答:[%s] 析长=%d"%((qb["answer"] or "")[:20],len(qb["analysis"] or "")))
    print("  A干:",sa.replace("\n"," ")[:50])
    print("  B干:",sb.replace("\n"," ")[:50])
con.close()

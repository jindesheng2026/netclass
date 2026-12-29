# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
for qid in (1337536,287844,1609955):
    r=c.execute("SELECT id,has_answer,pickable,is_final,stem,analysis,options,images FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*20,"#",r[0],"ha",r[1],"pk",r[2],"fin",r[3])
    blob="\n".join(x or "" for x in [r[4],r[5],r[6]])
    for m in re.finditer(r".{0,18}(ZXXK|学科网|来源[:：]).{0,18}",blob):
        print("  命中:",repr(m.group(0)))
c.close()

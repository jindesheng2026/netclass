# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
HEAD=re.compile(r"^\s*[一二三四五六七八九十]+[、.．][^。；;]*[。；;]")
NOTICE=re.compile(r"^\s*答题(时|前)[^。；;]*[。；;]")
for qid in (607840,627006):
    r=con.execute("SELECT stem,options FROM questions WHERE id=?",(qid,)).fetchone()
    st=r["stem"] or ""; b=st
    m=NOTICE.match(b)
    if m: b=b[m.end():]
    m=HEAD.search(b)
    if m: b=b[m.end():]
    print("#%d 剥后:[%s]"%(qid,b.strip()))
con.close()

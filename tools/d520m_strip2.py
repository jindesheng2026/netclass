# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
QNUM=re.compile(r"(?:^|\s)([0-9]{1,2})[．.、]\s*")
for qid in (607840,627006):
    r=con.execute("SELECT stem,options FROM questions WHERE id=?",(qid,)).fetchone()
    st=(r["stem"] or "").strip()
    ms=list(QNUM.finditer(st))
    # 第一个题号作为题面起点
    if ms:
        b=st[ms[0].start():].strip()
    else: b=st
    print("#%d 剥后:[%s]"%(qid,b))
con.close()

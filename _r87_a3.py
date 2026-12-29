# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (2126898,):
    r=c.execute("SELECT id,pickable,is_final,has_answer,opts_bad,txt_bad,txt_reason FROM questions WHERE id=?",(qid,)).fetchone()
    print(dict(r) if r else "nf")
# 6073 中 pk 字段取值分布
import collections
cnt=collections.Counter()
for r in c.execute("SELECT pickable,opts_bad FROM questions WHERE stem GLOB '*í*' OR analysis GLOB '*í*' OR answer GLOB '*í*' OR stem GLOB '*î*' OR analysis GLOB '*î*'"):
    cnt[(r['pickable'],r['opts_bad'])]+=1
print(cnt)
c.close()

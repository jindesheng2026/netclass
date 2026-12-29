# -*- coding: utf-8 -*-
import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("""SELECT q.id, q.resource_id, q.seq, q.qtype, q.stem, q.answer, q.analysis, q.has_answer,
                        r.name, r.subject, r.grade, r.path
                 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=1257286""").fetchone()
for k in q.keys():
    v = q[k]
    if isinstance(v, str) and len(v) > 900:
        v = v[:900] + " ...[截断]"
    print("== %s ==" % k)
    print(v)

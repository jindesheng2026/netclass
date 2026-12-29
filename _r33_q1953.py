# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
r = c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,
  q.analysis,q.images,q.has_answer,q.pickable,q.is_final,q.opts_bad,q.cond_bad,q.txt_bad,q.txt_reason,
  r.name,r.path,r.ext,r.grade,r.subject,r.parse_status,r.parser_ver
  FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=1953306""").fetchone()
if not r:
    print("库里无此题"); c.close(); raise SystemExit
labels = ["id","rid","seq","qtype","stem","options","answer","analysis","images","has_answer",
  "pickable","is_final","opts_bad","cond_bad","txt_bad","txt_reason","卷名","路径","ext","grade","subject","parse_status","parser_ver"]
for l,v in zip(labels,r):
    print(f"\n[{l}] {v}")
c.close()

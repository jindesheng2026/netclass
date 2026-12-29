# -*- coding: utf-8 -*-
import sys, json, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
r = c.execute("SELECT * FROM paper_drafts WHERE id=689").fetchone()
print("config:", (r["config"] or "")[:400])
ids = json.loads(r["question_ids"])
print("题数", len(ids))
for i, qid in enumerate(ids, 1):
    q = c.execute("SELECT q.id,q.qtype,q.sub,q.score,q.stem FROM questions q WHERE q.id=?", (qid,)).fetchone()
    if q:
        print(f"{i:2d} #{q['id']} {q['qtype']} {q['sub'] or '-'} {q['score']}分  {(q['stem'] or '')[:64]}".replace("\n"," "))
    else:
        print(i, qid, "缺失")

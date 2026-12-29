import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1837247, 1837248, 1837249, 1875098, 1875101, 1919406, 2078882):
    q = c.execute("SELECT id, resource_id, analysis, answer FROM questions WHERE id=?", (qid,)).fetchone()
    a = q["analysis"] or ""
    print("=" * 18, "#%s 卷%s 答案=%r" % (qid, q["resource_id"], (q["answer"] or "")[:40]))
    print(repr(a[:200]))

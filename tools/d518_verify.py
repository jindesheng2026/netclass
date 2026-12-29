# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
IDS = [2194487,2194486,2194488,2194483,2194126]
for qid in IDS:
    r = con.execute("SELECT id,resource_id,pickable,answer FROM questions WHERE id=?", (qid,)).fetchone()
    f = con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=?", (qid,)).fetchall()
    print("#%d pick=%s ans=%s flags=%s" % (qid, r["pickable"], (r["answer"] or "")[:12],
          [(x["flag"], x["sev"], x["active"]) for x in f]))
t = con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
p = con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
print("总", t, "在池", p, "池外", t-p)
con.close()

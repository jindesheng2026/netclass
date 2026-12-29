# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
for qid in [int(x) for x in sys.argv[1:]]:
    r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    print("=" * 100)
    print("#%d rid=%s seq=%s %s pick=%s" % (qid, r["resource_id"], r["seq"], r["qtype"], r["pickable"]))
    print("----- STEM -----"); print(r["stem"])
    print("----- ANSWER -----"); print(r["answer"])
    print("----- ANALYSIS (%d 字) -----" % len(r["analysis"] or "")); print(r["analysis"])
con.close()

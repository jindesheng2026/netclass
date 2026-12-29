# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
for rid in [int(x) for x in sys.argv[1:]]:
    rows = con.execute("""SELECT id,seq,qtype,stem,answer,analysis,pickable
                          FROM questions WHERE resource_id=? ORDER BY seq,id""", (rid,)).fetchall()
    print("=" * 110)
    print("rid=%s 题数=%d" % (rid, len(rows)))
    for r in rows:
        stem = (r["stem"] or "").replace("\n", " ")[:34]
        ans = (r["answer"] or "").replace("\n", " ")[:16]
        ana = (r["analysis"] or "").replace("\n", " ")[:44]
        print("  #%d seq=%s %s pick=%s | 干:%s | 答:%s | 析:%s" % (
            r["id"], r["seq"], r["qtype"], r["pickable"], stem, ans, ana))
con.close()

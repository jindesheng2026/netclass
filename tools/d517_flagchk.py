# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
for qid in (1910536, 1910539, 380519, 1668240, 2079388, 2188683, 1246102, 1780561):
    rows = con.execute("SELECT flag,sev,active,detail FROM quality_flags WHERE qid=?", (qid,)).fetchall()
    r = con.execute("SELECT pickable,qtype FROM questions WHERE id=?", (qid,)).fetchone()
    print("#%d pickable=%s qtype=%s flags=%s" % (qid, r["pickable"], r["qtype"],
          [(x["flag"], x["sev"], x["active"]) for x in rows]))
con.close()

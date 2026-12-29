# -*- coding: utf-8 -*-
import sqlite3, collections
con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
for qid in (1196197, 1202729):
    rows = con.execute("SELECT flag,sev,active,source,detail FROM quality_flags WHERE qid=?", (qid,)).fetchall()
    print("#%d" % qid, [(x["flag"], x["sev"], x["active"], x["source"]) for x in rows])
print("--- stem_has_ans 旧标按 source/sev ---")
for r in con.execute("SELECT sev,source,COUNT(*) n FROM quality_flags WHERE flag='stem_has_ans' GROUP BY sev,source ORDER BY n DESC"):
    print("  sev=%s source=%s n=%s" % (r["sev"], r["source"], r["n"]))
print("--- active=1 stem_has_ans sev0 抽样 ---")
for r in con.execute("SELECT qid,source,detail FROM quality_flags WHERE flag='stem_has_ans' AND sev=0 AND active=1 LIMIT 10"):
    print("  #%s [%s] %s" % (r["qid"], r["source"], (r["detail"] or "")[:40]))
con.close()

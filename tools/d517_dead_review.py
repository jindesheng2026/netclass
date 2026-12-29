# -*- coding: utf-8 -*-
import sqlite3, os, csv
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:%s\data\app.db?mode=ro" % ROOT, uri=True)
con.row_factory = sqlite3.Row
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "export", "d517_tiny_formula_final.csv"), encoding="utf-8-sig")))
dead = [x for x in rows if x["tier"] == "dead"]
print("dead 条数:", len(dead))
for x in dead:
    r = con.execute("SELECT id,resource_id,stem,answer,analysis,qtype,pickable,images FROM questions WHERE id=?", (x["qid"],)).fetchone()
    if not r: continue
    print("-" * 78)
    print("#%s rid=%s %s pick=%s 图=%s" % (r["id"], r["resource_id"], r["qtype"], r["pickable"], r["images"][:40]))
    print("  stem:", repr((r["stem"] or "").replace("\n", " ")[:80]))
    print("  ans :", repr((r["answer"] or "")[:40]))
    print("  ana :", repr((r["analysis"] or "").replace("\n", " ")[:40]))
con.close()

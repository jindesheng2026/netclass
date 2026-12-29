import json, sqlite3
d = json.load(open(r"E:\jin\netclass\data\_stem_headcut.json", encoding="utf-8"))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for x in d:
    q = c.execute("SELECT id, resource_id, seq, stem, answer FROM questions WHERE id=?", (x["qid"],)).fetchone()
    if not q:
        print("MISS", x["qid"]); continue
    st = (q["stem"] or "").replace("\n", "⏎")
    print("qid=%s rid=%s seq=%s [%s]" % (q["id"], q["resource_id"], q["seq"], x["subj"]))
    print("   %s" % st[:170])

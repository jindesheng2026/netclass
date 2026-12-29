import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
hits = {h["qid"]: h for h in json.load(open(r"E:\jin\netclass\data\_u3_B.json", encoding="utf-8"))}
for qid in (1165223, 1172023, 1176094, 1205916, 1155636):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    h = hits[qid]
    print("="*66)
    print("#%s 卷%s  ans=%r 候选 %s" % (qid, q["resource_id"], q["answer"], h["frac"]))
    print("STEM:", (q["stem"] or "")[:200].replace("\n"," ⏎ "))
    print("ANA:", (q["analysis"] or "")[-260:].replace("\n"," ⏎ "))

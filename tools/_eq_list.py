import json, sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
d = json.load(open(r"E:\jin\netclass\data\_eqempty_scan.json", encoding="utf-8"))["A"]
seen = set()
for x in d[:40]:
    if x["rid"] in seen: continue
    seen.add(x["rid"])
    q = c.execute("SELECT seq, qtype, stem, answer FROM questions WHERE id=?", (x["qid"],)).fetchone()
    print("qid=%-8s rid=%-6s seq=%-3s %-6s" % (x["qid"], x["rid"], q["seq"], q["qtype"]))
    print("   %s" % (q["stem"] or "").replace("\n", " ⏎ ")[:120])

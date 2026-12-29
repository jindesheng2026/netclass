import json, re, sqlite3
d = json.load(open(r"E:\jin\netclass\data\_stem_headcut.json", encoding="utf-8"))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
OPEN = re.compile(r"^\s*（")
for x in d:
    q = c.execute("SELECT id, resource_id, seq, stem FROM questions WHERE id=?", (x["qid"],)).fetchone()
    st = q["stem"] or ""
    if not OPEN.match(st):
        print("%-8s 不以（开头：%s" % (q["id"], st[:40].replace("\n"," "))); continue
    close = "）" in st[:60] or ")" in st[:60]
    seg = st[1:26].replace("\n", "⏎")
    print("%-8s rid=%-6s %s  括号内: %s" % (q["id"], q["resource_id"], "有闭合" if close else "【无闭合】", seg))

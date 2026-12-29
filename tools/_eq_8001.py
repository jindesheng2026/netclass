import json, re, sqlite3, fitz
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
loc = json.load(open(r"E:\jin\netclass\data\_eq_locate.json", encoding="utf-8"))
print("卷 8001 的 A 类题:")
for x in loc:
    if x["rid"] == 8001:
        q = c.execute("SELECT seq, stem, answer FROM questions WHERE id=?", (x["qid"],)).fetchone()
        print("  qid=%s seq=%s 锚=%s hit=%s | %s | 答:%s" % (x["qid"], q["seq"], x["anchor"], x["hit"], (q["stem"] or "")[:40], (q["answer"] or "")[:16]))
p = c.execute("SELECT path FROM resources WHERE id=8001").fetchone()[0]
doc = fitz.open(p)
t = " ".join(re.sub(r"\s+", " ", pg.get_text()) for pg in doc)
doc.close()
print("\n卷8001 文本层（填空段）:\n", t[t.find("二、填空题"): t.find("二、填空题")+700])

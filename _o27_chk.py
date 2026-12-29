import sqlite3, re, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
rows = cur.execute("select id,stem,answer from _o26_bak").fetchall() if False else None
ids = [r[0] for r in cur.execute("select id from _o26_bak").fetchall()]
bad = []
for qid in ids:
    stem, ans = cur.execute("select stem,answer from questions where id=?", (qid,)).fetchone()
    num = re.match(r"^([0-9]+(?:\.[0-9]+)?)", (ans or "").strip())
    if num and re.search(r"＝\s*" + re.escape(num.group(1)) + r"\s*(°|度|cm|m|元|人|个)[．。\.]?\s*$", stem):
        bad.append((qid, num.group(1), stem[-60:]))
print("bad", len(bad))
for b in bad:
    print(b)

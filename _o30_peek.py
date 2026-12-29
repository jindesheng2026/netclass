import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
for qid in (722833, 1163728, 1187154, 1875607, 2143479, 1948042):
    stem, ans, qt = c.execute("select stem,answer,qtype from questions where id=?", (qid,)).fetchone()
    print("=" * 40, qid, qt, "ans=", repr(ans))
    print(stem[-260:].replace("\n", " ⏎ "))

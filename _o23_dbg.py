import sqlite3, re, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
for qid in (1166046,1256976,1268514,1280226,1296273,1698167,1700019):
    stem, ans = c.execute("select stem,answer from questions where id=?", (qid,)).fetchone()
    print("=" * 30, qid, "ans=", repr(ans))
    for ln in stem.split("\n"):
        if ln.strip():
            print("  LINE:", repr(ln.strip()[-90:]))

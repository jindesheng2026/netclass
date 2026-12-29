import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
for t in ("q_report", "q_issue_tags"):
    cols = [x[1] for x in c.execute("PRAGMA table_info(%s)" % t).fetchall()]
    print("=" * 20, t, cols)
    rows = c.execute("select * from %s order by rowid desc limit 12" % t).fetchall()
    for r in rows:
        print("  ", r)

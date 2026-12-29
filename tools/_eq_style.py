import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for pat in ("⁻¹", "^(-1)", "）⁻", "⁰"):
    n = c.execute("SELECT COUNT(*) FROM questions WHERE stem LIKE ?", ("%" + pat + "%",)).fetchone()[0]
    print(repr(pat), n)
s = c.execute("SELECT id, stem FROM questions WHERE stem LIKE '%⁻¹%' AND stem LIKE '%计算%' LIMIT 4").fetchall()
for r in s: print("  #%s %s" % (r["id"], r["stem"][:80]))

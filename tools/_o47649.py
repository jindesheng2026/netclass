import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for q in c.execute("SELECT id, seq, qtype, options, answer FROM questions WHERE resource_id=47649 AND qtype='choice' ORDER BY seq LIMIT 3"):
    print(q["id"], q["seq"], repr(q["options"])[:300])
print("---seq unique?")
print(c.execute("SELECT COUNT(*), COUNT(DISTINCT seq) FROM questions WHERE resource_id=47649").fetchone())

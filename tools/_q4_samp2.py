import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, resource_id, stem FROM questions WHERE stem LIKE '%ì%' AND stem LIKE '%î%'").fetchall()
print("A2 总数", len(rows))
for q in rows[:8]:
    rn = conn.execute("SELECT name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("--- #%s [%s]" % (q["id"], (rn[0] if rn else "")[:26]))
    print(re.sub(r"\s+", " ", q["stem"])[:230])
conn.close()

import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, resource_id, stem, pickable FROM questions WHERE (stem LIKE '%ì%' OR stem LIKE '%î%') AND stem LIKE '%①%'").fetchall()
print("A3 总数", len(rows), "在池", sum(1 for q in rows if q["pickable"]))
for q in rows[:10]:
    rn = conn.execute("SELECT name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("--- #%s [%s]" % (q["id"], (rn[0] if rn else "")[:26]))
    print(re.sub(r"\s+", " ", q["stem"])[:220])
conn.close()

import os, sys, re, sqlite3, json
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, resource_id, stem, pickable FROM questions WHERE (stem LIKE '%不等式组%' OR stem LIKE '%不等式组%') AND (stem LIKE '%ì%' OR stem LIKE '%î%' OR stem LIKE '%í%')").fetchall()
print("A4 数学不等式组+cases 残渣:", len(rows), "在池", sum(1 for q in rows if q["pickable"]))
for q in rows[:10]:
    rn = conn.execute("SELECT name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("--- #%s [%s]" % (q["id"], (rn[0] if rn else "")[:26]))
    print(re.sub(r"\s+", " ", q["stem"])[:200])
json.dump([q["id"] for q in rows], open(r"data/_q4_brace.json", "w", encoding="utf-8"))
conn.close()

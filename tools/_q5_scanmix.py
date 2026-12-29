import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, resource_id, images, analysis, pickable FROM questions WHERE images IS NOT NULL AND images != '[]'").fetchall()
print("带图题总数", len(rows))
IMG_RE = re.compile(r"【IMG:([^\]】\s]+)")
B = []
for q in rows:
    try:
        imgs = json.loads(q["images"] or "[]")
    except Exception:
        continue
    a = q["analysis"] or ""
    refd = set(IMG_RE.findall(a))
    hit = [i for i in imgs if i in refd]
    if hit:
        B.append((q["id"], hit, q["pickable"]))
print("B 题干图混入解析图:", len(B), "在池", sum(1 for x in B if x[2]))
for x in B[:8]:
    print("  #%s -> %s" % (x[0], x[1]))
json.dump([x[0] for x in B], open(r"data/_q5_miximg.json", "w", encoding="utf-8"))
conn.close()

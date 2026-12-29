# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
clean = json.load(open(r"E:\jin\netclass\data\_p11_clean.json", encoding="utf-8"))
broken = json.load(open(r"E:\jin\netclass\data\_p11_broken.json", encoding="utf-8"))
TRIM = {1873613, 1879537, 2203151, 2207705, 1875820}
bad = [x[0] for x in clean if x[0] not in TRIM] + [x[0] for x in broken]
# 去重
bad = sorted(set(bad))
print("BAD:", len(bad))
# 复核这些都在池内 pickable=1
ph = ",".join("?"*len(bad))
rows = c.execute(f"SELECT COUNT(*) FROM questions WHERE id IN ({ph}) AND pickable=1", bad).fetchone()[0]
print("其中 pickable=1:", rows)
json.dump(bad, open(r"E:\jin\netclass\data\_p24_bad.json","w",encoding="utf-8"))
# 学段分布
from collections import Counter
g = Counter()
for qid in bad:
    r = c.execute("SELECT r.grade FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?", (qid,)).fetchone()
    g[r[0] if r else "?"] += 1
print(dict(g))

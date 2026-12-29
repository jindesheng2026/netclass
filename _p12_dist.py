# -*- coding: utf-8 -*-
import sqlite3, json, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
clean = json.load(open(r"E:\jin\netclass\data\_p11_clean.json", encoding="utf-8"))
broken = json.load(open(r"E:\jin\netclass\data\_p11_broken.json", encoding="utf-8"))
ids = [x[0] for x in clean] + [x[0] for x in broken]
ph = ",".join("?"*len(ids))
rows = cur.execute(f"""SELECT q.id, r.grade, r.subject, r.name FROM questions q
    JOIN resources r ON r.id=q.resource_id WHERE q.id IN ({ph})""", ids).fetchall()
meta = {x[0]: (x[1], x[2], x[3]) for x in rows}
from collections import Counter
g = Counter(); s = Counter()
for qid, *_ in clean:
    gr, su, _ = meta.get(qid, ("?", "?", ""))
    g[gr] += 1; s[su] += 1
print("clean_head", len(clean))
print("grade:", dict(g))
print("subject:", dict(s))
# 形态甲：D 含分段函数符号/花括号/下一题方程
SEG = ["\uf0ec", "\uf0ef", "\uf0ea", "\uf0f7", "\uf055", "\uf0f8", "\uf0eb", "\uf0e7", "\uf0e8", "ì", "í", "î", "{", "｛"]
jia = []; yi = []
for x in clean:
    qid, rid, ans, lens, arr, stem = x
    d = arr[3]
    if any(k in d for k in SEG):
        jia.append(x)
    else:
        yi.append(x)
print("形态甲(D分段函数/括号粘连):", len(jia), " 形态乙(其他):", len(yi))
json.dump([[x[0],x[1],x[2],x[3],x[4],x[5]] for x in jia],
          open(r"E:\jin\netclass\data\_p12_jia.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump([[x[0],x[1],x[2],x[3],x[4],x[5]] for x in yi],
          open(r"E:\jin\netclass\data\_p12_yi.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
for x in yi[:20]:
    print("-"*22)
    print(x[0], meta.get(x[0],("?","?",""))[:2], "ans", repr(x[2]))
    for y in x[4]:
        print("   ", repr(y[:60]))

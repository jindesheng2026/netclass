# -*- coding: utf-8 -*-
"""答案反查回填抽检：从备份 json 随机取 N 条，打印试卷题干 + 补入答案"""
import os, json, glob, random, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
allp = []
for p in sorted(glob.glob(r"data\backup\答案反查回填_*.json")):
    for r in json.load(open(p, encoding="utf-8")):
        for q in r.get("pairs", []):
            allp.append((r, q))
random.seed(11)
pick = random.sample(allp, min(24, len(allp)))
out = []
for r, q in pick:
    st = c.execute("SELECT seq,stem FROM questions WHERE id=?", (int(q["qid"]),)).fetchone()
    if not st:
        continue
    out.append("试卷 %-6s %s\n  题#%s seq%s %s\n  补答: %s"
               % (r["std"], (r["std_name"] or "")[:44], q["qid"], st[0],
                  (st[1] or "").replace("\n", " ")[:110], (q["ans"] or "").replace("\n", " ")[:110]))
open(r"data\_rev_qc.txt", "w", encoding="utf-8").write("\n\n".join(out))
print("抽检", len(out), "条")

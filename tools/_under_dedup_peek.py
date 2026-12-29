# -*- coding: utf-8 -*-
"""抽样看卷内重复组（保留 vs 删除的题干）"""
import os, sys, re, json, sqlite3, random
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)


def norm(s):
    s = re.sub(r"\s+", "", s or "")
    return re.sub(r"[\u3000\xa0]", "", s)


ids = json.load(open(r"data\export\重解_rids.json", encoding="utf-8"))
random.seed(3)
c = sqlite3.connect(r"data/app.db")
c.row_factory = sqlite3.Row
shown = 0
for rid in random.sample(ids, 300):
    qs = [dict(x) for x in c.execute(
        "SELECT id,seq,qtype,stem,answer,has_answer FROM questions WHERE resource_id=? ORDER BY seq", (rid,))]
    d = {}
    for q in qs:
        k = norm(q["stem"])[:120]
        if len(k) < 20:
            continue
        d.setdefault(k, []).append(q)
    for k, g in d.items():
        if len(g) < 2:
            continue
        g = sorted(g, key=lambda q: (-q["has_answer"], -len(q["stem"] or ""), q["seq"]))
        print("\n卷 %d %s" % (rid, (c.execute("SELECT name FROM resources WHERE id=?", (rid,)).fetchone()[0] or "")[:40]))
        for q in g:
            print("   #%-8s seq%-4s 答%d | %s" % (q["id"], q["seq"], q["has_answer"],
                  (q["stem"] or "").replace("\n", " ")[:100]))
            print("       ANS: %s" % (q["answer"] or "").replace("\n", " ")[:70])
        shown += 1
        if shown >= 10:
            sys.exit(0)

# -*- coding: utf-8 -*-
"""抽样眼验：可修卷×字符里随机取 8 个，打印替换前后各 3 处上下文"""
import os, sys, json, random, sqlite3, collections
os.chdir(r"E:\jin\netclass")
d = json.load(open(r"data\_sym_fix.json", encoding="utf-8"))
ch = d["changes"]
random.seed(20261208)
pick = random.sample(ch, 10)
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for x in pick:
    rid, k, to = x["rid"], x["ch"], x["to"]
    res = c.execute("SELECT name, subject FROM resources WHERE id=?", (rid,)).fetchone()
    print("=" * 70)
    print(rid, res["subject"], res["name"][:46], "→", k, "换", to)
    shown = 0
    for r in c.execute("SELECT id, stem, answer, analysis FROM questions WHERE resource_id=? ORDER BY id", (rid,)):
        for fld in ("stem", "answer", "analysis"):
            v = r[fld] or ""
            if k in v and shown < 3:
                i = v.index(k)
                seg = v[max(0, i - 45):i + 45].replace("\n", "⏎")
                print("  q%d %s: …%s…" % (r["id"], fld, seg))
                print("        → …%s…" % v[max(0, i - 45):i + 45].replace(k, to).replace("\n", "⏎"))
                shown += 1
        if shown >= 3:
            break

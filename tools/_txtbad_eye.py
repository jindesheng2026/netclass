# -*- coding: utf-8 -*-
"""三类坏相样本细看：能不能安全重建分式 / 怎么删页眉"""
import os, re, json, sqlite3, random
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
hits = json.load(open(r"data\_txtbad_scan.json", encoding="utf-8"))
bytag = {}
for h in hits:
    for t in h["tags"]:
        bytag.setdefault(t, []).append(h)

def show(tag, n=6, field="stem"):
    print("\n===== %s (%d) =====" % (tag, len(bytag.get(tag, []))))
    random.seed(5)
    for h in random.sample(bytag.get(tag, []), min(n, len(bytag.get(tag, [])))):
        r = c.execute("SELECT stem, answer FROM questions WHERE id=?", (h["id"],)).fetchone()
        print("--- 题%s 卷%s#%s" % (h["id"], h["rid"], h["seq"]))
        print((r["stem"] or "")[:300].replace("\n", "⏎"))
        if "页眉" in tag:
            print("  [answer] %s" % (r["answer"] or "")[:120].replace("\n", "⏎"))

show("页眉页残")
show("页眉带卷名")
show("分数孤行")
show("空心公式")

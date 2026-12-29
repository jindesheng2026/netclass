# -*- coding: utf-8 -*-
import csv, glob, os, sqlite3
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cs = [x for x in glob.glob(os.path.join(EXP, "outside_rescue_plan_20*.csv")) if "bak" not in x]
plan = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
mt = [p for p in plan if p["act"] == "mixed_tail"]
print("mixed_tail", len(mt))
diffs = []
for p in mt:
    diffs.append(len(p["old"]) - len(p["new"]))
import collections
print("截断长度差分布", collections.Counter(diffs))
print("截断<10字条数", sum(1 for d in diffs if d < 10))
for p in mt[:6]:
    d = con.execute("SELECT analysis FROM questions WHERE id=?", (p["qid"],)).fetchone()
    print(f"\n qid={p['qid']} 旧{len(p['old'])} 新{len(p['new'])} 截掉{len(p['old'])-len(p['new'])}")
    print("  新尾:", repr(p["new"][-50:]))
    print("  旧尾:", repr(p["old"][-50:]))
con.close()

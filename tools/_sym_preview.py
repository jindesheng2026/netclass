# -*- coding: utf-8 -*-
import os, sys, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
d = json.load(open(r"data\_sym_fix.json", encoding="utf-8"))
ch = d["changes"]; sk = d["skipped"]
print("可修卷×字符", len(ch), "涉及卷", len({x['rid'] for x in ch}))
print("按字符", collections.Counter(x["ch"] for x in ch))
print("跳过", len(sk), collections.Counter(x["why"][:14] for x in sk).most_common())
print("\n混合清单前 20:")
for x in sk:
    if x["why"].startswith("混合"):
        print(" ", x["rid"], x["ch"], x["why"][:60])
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
# 每卷题数 + 字段数
fixrid = {x["rid"]: x["ch"] for x in ch}
multi = collections.Counter(q["rid"] for q in ch)
print("\n同卷多字符:", [k for k, v in multi.items() if v > 1][:20])
q = 0; f = 0; chars = 0; rids = set()
for r in c.execute("SELECT id, resource_id, stem, answer, analysis FROM questions"):
    if r["resource_id"] in fixrid:
        rids.add(r["resource_id"])
        n = 0
        for fld in ("stem", "answer", "analysis"):
            v = r[fld] or ""
            for k, to in (("¹", "≠"), ("£", "≤"), ("¥", "≥")):
                n2 = v.count(k)
                if n2:
                    f += 1; chars += n2
        if n: pass
        if any((r[fld] or "").count(k) for fld in ("stem","answer","analysis") for k in "¹£¥"):
            q += 1
print("影响 题数", q, " 字段数", f, " 字符数", chars, " 卷数", len(rids))
# 736727
print("\n736727:", [(x["rid"], x["ch"]) for x in ch if x["rid"] == 736727])
rr = c.execute("SELECT id,name,subject FROM resources WHERE id=736727").fetchone()
print(rr["id"], rr["subject"], rr["name"][:40])

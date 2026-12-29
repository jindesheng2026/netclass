# -*- coding: utf-8 -*-
"""Q32 line_break 全库复扫（只读 dry）：在池/池外分计，导出命中 CSV，校验代表/对照题。"""
import sqlite3, os, sys, csv, collections, time
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

hit = {"在池": [], "池外": []}
cnt = collections.Counter()
t0 = time.time(); n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,pickable FROM questions"):
    qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
    hits = qa.check_q(qd)
    lb = [h for h in hits if h[0] == "line_break"]
    if lb:
        bucket = "在池" if r["pickable"] == 1 else "池外"
        hit[bucket].append((r["id"], r["qtype"], lb[0][2], (r["stem"] or "").replace("\n", " / ")))
    for flag, sev, _d in hits:
        cnt[(flag, sev)] += 1
    n += 1
    if n % 100000 == 0:
        print("...", n, "%.0fs" % (time.time()-t0), flush=True)

print("扫描", n, "| line_break 在池", len(hit["在池"]), "| 池外", len(hit["池外"]))
print("--- 全库 flag 计数 ---")
for (flag, sev), c in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f"  {flag:22s} sev={sev} {c}")

for b in ("在池", "池外"):
    p = os.path.join(ROOT, "data", "export", "d507_lb_%s.csv" % b)
    with open(p, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp); w.writerow(["id", "qtype", "detail", "stem"])
        w.writerows(hit[b])
    print(b, "清单", len(hit[b]), p)

# 代表 / 对照题校验
check = {1885929: "应命中", 1885898: "应命中", 1885965: "应命中",
         391683: "应排除(直线名)", 129159: "应排除(步骤标号)", 709799: "应排除(数列)",
         1143043: "应排除(多图图注)", 863296: "应排除(长材料)"}
hitids = {x[0] for x in hit["在池"] + hit["池外"]}
for qid, exp in check.items():
    r = con.execute("SELECT id FROM questions WHERE id=?", (qid,)).fetchone()
    if not r:
        print(f"  {qid} 不存在"); continue
    print(f"  {qid} {'命中' if qid in hitids else '未命中'}  [{exp}]")
con.close()

# -*- coding: utf-8 -*-
"""全量在池复扫：逐题 qa.check_q 聚合 flag/sev 计数，导出 sev1 真坏清单（单进程权威口径）。
只读 dry，不写库。输出计数到 stdout，清单 CSV。"""
import sqlite3, sys, os, re, csv, collections, time
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

cnt = collections.Counter()
sev1 = []
t0 = time.time()
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1"):
    qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
    hits = qa.check_q(qd)
    for flag, sev, detail in hits:
        cnt[(flag, sev)] += 1
        if sev == 1:
            sev1.append((r["id"], r["resource_id"], flag, r["qtype"], r["has_answer"] or 0,
                         (r["stem"] or "").replace("\n", " ")[:70]))
    n += 1
    if n % 100000 == 0:
        print("...", n, "%.0fs" % (time.time()-t0), flush=True)

print("="*16, "在池复扫", n, "题，用时 %.0fs" % (time.time()-t0))
for (flag, sev), c in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f"  {flag:22s} sev={sev} {c}")

out = r"E:\jin\netclass\data\export\d506_full_rescan_sev1.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "flag", "qtype", "has_answer", "stem"])
    w.writerows(sev1)
print("sev1 清单", len(sev1), out)
con.close()


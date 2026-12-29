# -*- coding: utf-8 -*-
"""exp_flat 判据全库复扫（只读 dry）：在池/池外分别统计命中，导出抽样 CSV。"""
import sqlite3, sys, os, collections, csv, time
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

cnt = collections.Counter(); subj = collections.Counter(); rows = []
t0 = time.time()
for pickable in (1, 0):
    n = 0
    for r in con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=?", (pickable,)):
        qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
        try:
            hits = [h for h in qa.check_q(qd) if h[0] == "exp_flat"]
        except Exception:
            hits = []
        if hits:
            tag = "在池" if pickable == 1 else "池外"
            cnt[tag] += 1; subj[qd["_subject"]] += 1
            if len(rows) < 300:
                rows.append((r["id"], r["qtype"], qd["_subject"], pickable,
                             (qd["stem"] or "")[:40].replace("\n", " ")))
        n += 1
    print("pickable=%s 扫 %d 题 %.0fs" % (pickable, n, time.time()-t0), flush=True)

print("exp_flat 命中:", dict(cnt), "合计", sum(cnt.values()))
print("学科:", dict(subj))
with open(os.path.join(ROOT, "data", "export", "d507_exp_flat_hits.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["qid", "qtype", "subject", "pickable", "stem"]); w.writerows(rows)
con.close()

# -*- coding: utf-8 -*-
"""D516 既有判据全库复扫（dry，不写库）：统计在池题命中各 STRUCTURAL/R 判据数量与 sev。"""
import sqlite3, os, sys, collections, csv
sys.path.insert(0, r"E:\jin\netclass")
import qa

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = qa._subject_map(con)

cnt = collections.Counter()
sev_map = {}
detail_sample = {}
n = 0
for r in con.execute("SELECT id,resource_id,seq,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1"):
    d = {k: r[k] for k in r.keys()}
    d["_subject"] = smap.get(d["resource_id"], "")
    for flag, sev, det in qa.check_q(d):
        if isinstance(det, dict):
            detail = det.get("detail", "")
            sev = det.get("sev", sev)
        else:
            detail = det or ""
        cnt[flag] += 1
        sev_map.setdefault(flag, collections.Counter())[sev] += 1
        detail_sample.setdefault(flag, (d["id"], detail))
    n += 1

print("在池扫描", n)
for flag, c in cnt.most_common():
    print(f"{flag:22s} n={c:6d} sev={dict(sev_map[flag])}")

os.makedirs(os.path.join(ROOT, "data", "export"), exist_ok=True)
with open(os.path.join(ROOT, "data", "export", "d516_rescan_flags.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["flag", "n", "sev", "sample_id", "sample_detail"])
    for flag, c in cnt.most_common():
        sid, det = detail_sample[flag]
        w.writerow([flag, c, dict(sev_map[flag]), sid, (det or "")[:80]])
con.close()

# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
sys.path.insert(0, r"E:\jin\netclass")
import qa
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = qa._subject_map(con)
buckets = collections.defaultdict(list)
for r in con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1"):
    d = {k: r[k] for k in r.keys()}
    d["_subject"] = smap.get(d["resource_id"], "")
    for flag, sev, det in qa.check_q(d):
        if flag != "stem_has_ans": continue
        if not isinstance(det, dict): continue
        detail, sd = det.get("detail",""), det.get("sev",sev)
        if sd != 2: continue
        if "空壳" in detail: buckets["shell"].append((r["id"],(r["answer"] or "")[:26],(r["stem"] or "")[:34],bool((r["analysis"] or "").strip())))
        elif "残片尾" in detail or "塌陷残片" in detail: buckets["frag"].append((r["id"],(r["answer"] or "")[:26],(r["stem"] or "")[:34],bool((r["analysis"] or "").strip())))
        else: buckets["other"].append((r["id"],detail[:26]))
for k,v in buckets.items():
    print(k, len(v))
random.seed(3)
for k in ("shell","frag"):
    print("\n==== %s 抽样 ====" % k)
    for x in random.sample(buckets[k], min(12, len(buckets[k]))):
        print(" #", x[0], "| ans:", x[1], "| 解析:", x[3], "| 题干:", x[2])
con.close()

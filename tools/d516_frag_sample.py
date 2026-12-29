# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
sys.path.insert(0, r"E:\jin\netclass")
import qa
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = qa._subject_map(con)
frag, other = [], []
for r in con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1"):
    d = {k: r[k] for k in r.keys()}
    d["_subject"] = smap.get(d["resource_id"], "")
    for flag, sev, det in qa.check_q(d):
        if flag != "stem_has_ans": continue
        if isinstance(det, dict):
            detail, sd = det.get("detail",""), det.get("sev",sev)
        else:
            detail, sd = str(det), sev
        if sd != 2: continue
        if "错位碎片" in detail:
            frag.append((r["id"], r["qtype"], (r["answer"] or "")[:30], (r["stem"] or "")[:40], bool((r["analysis"] or "").strip())))
        else:
            other.append((r["id"], detail[:30]))
print("碎片闸口命中:", len(frag), " 其他留档:", len(other))
random.seed(11)
for x in random.sample(frag, min(24, len(frag))):
    print(" #", x[0], x[1], "| ans:", x[2], "| 解析:", x[4])
    print("    题干:", x[3])
con.close()

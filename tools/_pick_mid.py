# -*- coding: utf-8 -*-
import csv, json, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
idx = {}
for r in csv.DictReader(open(r"E:\jin\netclass\data\export\中图_120_299_20261206.csv", encoding="utf-8-sig")):
    idx[r["rel"]] = (int(r["w"]), int(r["h"]))
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
a = []; b = []
for qid, rid, stem, im in con.execute("select id,resource_id,stem,images from questions where pickable=1 and coalesce(images,'') not in ('','[]')"):
    try: arr = json.loads(im)
    except Exception: continue
    hits = []
    for x in arr:
        fn = x if isinstance(x, str) else (x.get("path") or x.get("f") or "")
        k = "%s/%s" % (rid, fn.split("/")[-1])
        if k in idx: hits.append((fn.split("/")[-1], idx[k]))
    if not hits: continue
    s = stem or ""
    if "如图" in s: a.append((qid, hits[:3], s[:40]))
    elif any(w >= 180 and h >= 100 for _, (w, h) in hits): b.append((qid, hits[:3], s[:40]))
print("如图候选", len(a), " 非如图候选", len(b))
for x in a[:4]: print("  如图", x)
for x in b[:4]: print("  非如图", x)

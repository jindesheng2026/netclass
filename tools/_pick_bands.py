# -*- coding: utf-8 -*-
import csv, json, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
idx = {}
for r in csv.DictReader(open(r"E:\jin\netclass\data\export\中图_120_299_20261206.csv", encoding="utf-8-sig")):
    idx[r["rel"]] = (int(r["w"]), int(r["h"]))
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
buckets = {"A": [], "B": [], "C": [], "D": []}
for qid, rid, stem, im in con.execute("select id,resource_id,stem,images from questions where pickable=1 and coalesce(images,'') not in ('','[]')"):
    s = stem or ""
    try: arr = json.loads(im)
    except Exception: continue
    for x in arr:
        fn = x if isinstance(x, str) else (x.get("path") or x.get("f") or "")
        w, h = idx.get("%s/%s" % (rid, fn.split("/")[-1]), (0, 0))
        if not (100 <= h <= 320 and h <= w * 1.6): continue
        if "如图" in s:
            k = "A" if w < 180 else ("B" if w >= 240 else None)
        else:
            k = "C" if w < 180 else ("D" if w >= 240 else None)
        if k and len(buckets[k]) < 3:
            buckets[k].append((qid, fn, w, h, s[:34]))
        break
for k, v in buckets.items():
    print(k, v)

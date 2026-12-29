# -*- coding: utf-8 -*-
import csv, json, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
idx = {}
for r in csv.DictReader(open(r"E:\jin\netclass\data\export\中图_120_299_20261206.csv", encoding="utf-8-sig")):
    idx[r["rel"]] = (int(r["w"]), int(r["h"]))
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
out = []
for qid, rid, stem, im in con.execute("select id,resource_id,stem,images from questions where pickable=1 and coalesce(images,'') not in ('','[]')"):
    s = stem or ""
    if "如图" in s or "图" in s: continue
    try: arr = json.loads(im)
    except Exception: continue
    for x in arr:
        fn = x if isinstance(x, str) else (x.get("path") or x.get("f") or "")
        k = "%s/%s" % (rid, fn.split("/")[-1])
        w, h = idx.get(k, (0, 0))
        if 200 <= w <= 299 and 100 <= h <= 200:
            out.append((qid, fn, w, h, s[:30])); break
print(len(out))
for x in out[:5]: print(x)

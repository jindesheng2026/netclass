# -*- coding: utf-8 -*-
import csv, sqlite3, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
ext = collections.Counter(); pdfrids = set()
for r in rows:
    e, p = c.execute("select ext, path from resources where id=?", (int(r["卷id"]),)).fetchone()
    ext[e] += 1
    if e == ".pdf": pdfrids.add((int(r["卷id"]), p))
print("按类型", dict(ext), "| PDF 卷", len(pdfrids))
import os
miss = [p for _, p in pdfrids if not os.path.exists(p)]
print("文件缺失", len(miss))
for m in miss[:3]: print("  ", m)
for rid, p in sorted(pdfrids)[:3]: print(rid, p)

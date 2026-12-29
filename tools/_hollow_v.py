# -*- coding: utf-8 -*-
import csv, sqlite3, random, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\数理化体检_20261205.csv", encoding="utf-8-sig")))
hollow = [r for r in rows if r["问题类型"] == "题干空壳"]
print("题干空壳", len(hollow))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
random.seed(5)
cnt = collections.Counter()
for r in random.sample(hollow, 12):
    q = c.execute("select stem, options, qtype, images from questions where id=?", (int(r["题id"]),)).fetchone()
    print("\n qid%s rid%s %s [%s] opts=%r imgs=%r" % (r["题id"], r["卷id"], q[2], r["学科"], (q[1] or "")[:60], (q[3] or "")[:50]))
    print("   stem:", repr(q[0]))

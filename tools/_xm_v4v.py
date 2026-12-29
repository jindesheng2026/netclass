# -*- coding: utf-8 -*-
import csv, sqlite3, random
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
print("总", len(rows))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
random.seed(11)
ok = 0
for r in random.sample(rows, 8):
    qa = c.execute("select stem from questions where id=?", (int(r["前题id"]),)).fetchone()
    qb = c.execute("select stem from questions where id=?", (int(r["后题id"]),)).fetchone()
    s = qa[0] or ""
    cut = int(r["切点"])
    print("\n== 卷%s %s seq%s 重叠%s字" % (r["卷id"], (r["卷名"] or "")[:20], r["前seq"], r["重叠字数"]))
    print("  A 全文:", repr(s[:150]))
    print("  切点后应删:", repr(s[cut:cut+50]))
    print("  B 开头:", repr((qb[0] or "")[:50]))

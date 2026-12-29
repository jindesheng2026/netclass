# -*- coding: utf-8 -*-
import csv, sqlite3, re
rows = [r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")) if r["归类"] == "真吞并(应切分)"]
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("共", len(rows))
for i, r in enumerate(rows, 1):
    a = (c.execute("select stem from questions where id=?", (int(r["前题id"]),)).fetchone()[0] or "")
    cut = int(r["切点"])
    print("\n%02d 卷%s seq%s qid%s" % (i, r["卷id"], r["前seq"], r["前题id"]))
    print("   保留:", repr(a[:cut][-55:]))
    print("   删除:", repr(a[cut:cut+55]))

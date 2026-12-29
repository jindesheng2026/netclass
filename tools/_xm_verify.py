# -*- coding: utf-8 -*-
import csv, sqlite3, random
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
print("总", len(rows))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
random.seed(7)
for t in ("题干吞下题开头", "解析吞下题开头", "选项吞下题开头"):
    sub = [r for r in rows if r["类型"] == t]
    print("\n===== %s  %d 对" % (t, len(sub)))
    for r in random.sample(sub, min(3, len(sub))):
        qa = c.execute("select stem, options, analysis from questions where id=?", (int(r["前题id"]),)).fetchone()
        print("\n [卷%s %s] qid %s" % (r["卷id"], (r["卷名"] or "")[:26], r["前题id"]))
        print("  stem尾:", repr((qa[0] or "")[-70:]))
        print("  analysis尾:", repr((qa[2] or "")[-70:]))
        print("  opts:", repr((qa[1] or "")[:90]))
        print("  >>> 下题开头:", repr(r["后题开头"][:40]))

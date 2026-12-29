# -*- coding: utf-8 -*-
import csv, sqlite3, random
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
random.seed(3)
for r in random.sample(rows, 6):
    qa = c.execute("select stem, options, analysis from questions where id=?", (int(r["前题id"]),)).fetchone()
    qb = c.execute("select stem from questions where id=?", (int(r["后题id"]),)).fetchone()
    fld = {"题干": qa[0], "选项": qa[1], "答案": None, "解析": qa[2]}[r["落点"]]
    print("\n== 卷%s %s | qid %s seq%s [%s] 切点%s/%s" % (r["卷id"], (r["卷名"] or "")[:22], r["前题id"], r["前seq"], r["落点"], r["切点"], r["原长"]))
    print("  前题 %s 尾 60:" % r["落点"], repr((fld or "")[-60:]))
    print("  下题 stem 头:", repr((qb[0] or "")[:60]))

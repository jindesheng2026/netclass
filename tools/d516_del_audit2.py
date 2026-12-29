# -*- coding: utf-8 -*-
import csv, os, sqlite3, glob
exp = r"E:\jin\netclass\data\export"
for f in ["legacy_del_bak_20261218_1206.csv", "m1_review_del_bak_20261218_1157.csv",
          "d508_tail_stray_del_bak_20261218_1154.csv", "d508_tail_stray_del_bak_20261218_1153.csv"]:
    p = os.path.join(exp, f)
    if os.path.exists(p):
        with open(p, encoding="utf-8-sig") as fh:
            n = sum(1 for _ in csv.reader(fh)) - 1
        print(f, "行数:", n)
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("\nOUTDEL 留痕按来源:")
for r in c.execute("SELECT source, COUNT(*) FROM q_review_log WHERE action='OUTDEL' GROUP BY source ORDER BY 2 DESC"):
    print(" ", r[0], r[1])
c.close()

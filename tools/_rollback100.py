# -*- coding: utf-8 -*-
import csv, re, sqlite3
P = r"E:\jin\netclass\data\export\PDF公式裁图精修_20261205.csv"
rows = list(csv.DictReader(open(P, encoding="utf-8-sig")))
def ratio(s):
    s = re.sub(r"【IMG:[^】]*】", "", s or "").strip()
    if not s: return 0.0
    return len(re.findall(r"[\u4e00-\u9fff]", s)) / len(s)
good = [r for r in rows if ratio(r["新题干"]) >= 0.75]
bad  = [r for r in rows if ratio(r["新题干"]) < 0.75]
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.executemany("update questions set pickable=0 where id=?", [(int(r["题id"]),) for r in bad])
c.commit()
print("保留", len(good), "回退出池", len(bad))
print("池内 pickable=1:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
with open(P, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["题id","卷id","seq","原题干","新题干","原pickable","判定"])
    for r in rows:
        w.writerow([r["题id"],r["卷id"],r["seq"],r["原题干"],r["新题干"],r["原pickable"],
                    "保留" if ratio(r["新题干"]) >= 0.75 else "回退出池"])
import random; random.seed(5)
for r in random.sample(good, 6): print("  ", r["题id"], "|", r["新题干"][:80])


# -*- coding: utf-8 -*-
import csv, collections, sqlite3, json
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\图片体检_全量_20261205.csv", encoding="utf-8-sig")))
print("命中", len(rows))
by = collections.Counter(r["问题"] for r in rows)
rids = collections.defaultdict(set)
for r in rows: rids[r["问题"]].add(r["卷id"])
print("%-10s %8s %8s" % ("类型","图数","卷数"))
for k, v in by.most_common(): print("%-10s %8d %8d" % (k, v, len(rids[k])))
allrid = set(r["卷id"] for r in rows)
print("涉及卷合计", len(allrid))
# 按卷聚合，找重灾卷
per = collections.Counter(r["卷id"] for r in rows)
print("命中图最多的卷:", per.most_common(10))
# 学科分布
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
sub = collections.Counter(); name = {}
for rid in allrid:
    row = c.execute("select subject, name from resources where id=?", (rid,)).fetchone()
    if row: sub[row[0]] += 1; name[rid] = row[1]
print("按学科(卷数):", dict(sub))
# 导出按卷汇总
out = r"E:\jin\netclass\data\export\图片体检_全量_按卷汇总_20261205.csv"
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["卷id","卷名","学科","命中图数","涉及类型"])
    for rid, n in per.most_common():
        types = sorted(set(r["问题"] for r in rows if r["卷id"]==rid))
        s = c.execute("select coalesce(subject,''), name from resources where id=?", (rid,)).fetchone() or ("","")
        w.writerow([rid, (s[1] or "")[:60], s[0], n, "/".join(types)])
print("汇总 CSV ->", out)

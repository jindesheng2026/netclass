# -*- coding: utf-8 -*-
import csv, sqlite3, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\规则全量检测_20261205.csv", encoding="utf-8-sig")))
print("CSV 列:", list(rows[0].keys()) if rows else "空")
print("总行", len(rows))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
subj = {}
for rid, s in c.execute("select id, subject from resources"): subj[rid] = s
cnt = collections.Counter(); volcnt = collections.defaultdict(set)
key = "卷id" if "卷id" in rows[0] else list(rows[0].keys())[0]
for r in rows:
    rid = r.get("卷id") or r.get("resource_id")
    if not rid: continue
    s = subj.get(int(rid))
    if s in ("数学","物理","化学"):
        name = r.get("规则") or r.get("名称") or r.get("判据") or "?"
        cnt[(s, name)] += 1
        volcnt[(s, name)].add(rid)
for k in sorted(cnt, key=lambda x: -cnt[x])[:20]:
    print("  %-4s %-24s 题%-6s 卷%s" % (k[0], k[1], cnt[k], len(volcnt[k])))
print("\n数理化命中合计", sum(v for k, v in cnt.items() if k[0] in ("数学","物理","化学")))

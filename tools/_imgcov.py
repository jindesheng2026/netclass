# -*- coding: utf-8 -*-
import sqlite3, json, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = """select count(*), sum(case when q.images is not null and trim(q.images) not in ('','[]') then 1 else 0 end)
       from questions q join resources r on q.resource_id=r.id
       where q.pickable=1 and r.subject in ('数学','物理','化学')"""
tot, img = c.execute(q).fetchone()
print("数理化池内题", tot, "| 带图题", img, "| 纯文本", tot-img)
# 图片引用总数
n = 0; rid = set()
for (s,) in c.execute("""select q.images from questions q join resources r on q.resource_id=r.id
       where q.pickable=1 and r.subject in ('数学','物理','化学') and q.images is not null and q.images<>'' and q.images<>'[]'"""):
    try: n += len(json.loads(s))
    except: pass
print("图片引用总数", n)
# 体检 CSV 覆盖的题数
import csv
ids = set(); kinds = collections.Counter()
with open(r"E:\jin\netclass\data\export\数理化体检_20261205.csv", encoding="utf-8-sig") as f:
    rd = csv.DictReader(f)
    for row in rd:
        kinds[row["问题类型"]] += 1
        ids.add(row["题id"])
print("体检CSV 明细行", sum(kinds.values()), "| 去重题", len(ids))
for k, v in kinds.most_common(): print("  ", k, v)

# -*- coding: utf-8 -*-
r"""pick_vis.py —— 挑视觉重解析试点卷：B 级 + 题数少 + 公式失效重"""
import csv, sqlite3

CSV = r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
DB = r'E:\jin\netclass\data\app.db'

c = sqlite3.connect(DB)
gate = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
cnt = dict(c.execute("select resource_id, count(*) from questions where pickable=1 group by resource_id"))

rows = []
with open(CSV, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['级别'] != 'B':
            continue
        rid = int(r['卷id'])
        n = int(r['题数'] or 0)
        if not (8 <= n <= 22):
            continue
        rows.append((rid, n, r['年级'], r['学科'], r['题干断裂'], r['选项塌陷'], r['题干乱插°'],
                     r['PUA%'], r['FFFD%'], (r['卷名'] or '')[:44], rid in gate, cnt.get(rid, 0)))

rows.sort(key=lambda x: -int(x[5] or 0) * 3 - float(x[8] or 0) * 10 - int(x[4] or 0))
print('B 级小卷候选 %d 个（题数 8~22），按缺陷严重度排序前 15：\n' % len(rows))
print('%-8s %-3s %-4s %-3s %-3s %-3s %-5s %-5s %-4s %s' %
      ('卷id', '题', '学科', '断', '塌', '乱', 'PUA%', 'FFFD%', '可用', '卷名'))
for r in rows[:15]:
    print('%-8d %-3d %-4s %-3s %-3s %-3s %-5s %-5s %-4d %s' %
          (r[0], r[1], r[3], r[4], r[5], r[6], r[7], r[8], r[11], r[9]))
c.close()

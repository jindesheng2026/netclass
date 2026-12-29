# -*- coding: utf-8 -*-
r"""pick_vis2.py —— 再筛：B 级 + 题数 8~25 + PDF 页数 <=6（视觉重解析成本可控）"""
import csv, sqlite3, os, sys
import fitz
CSV = r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
DB = r'E:\jin\netclass\data\app.db'

c = sqlite3.connect(DB)
gate = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
cnt = dict(c.execute("select resource_id, count(*) from questions where pickable=1 group by resource_id"))
path = dict(c.execute("select id, path from resources"))

out = []
with open(CSV, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['级别'] != 'B':
            continue
        rid = int(r['卷id'])
        n = int(r['题数'] or 0)
        if not (8 <= n <= 25):
            continue
        p = path.get(rid) or ''
        if not p.lower().endswith('.pdf') or not os.path.exists(p):
            continue
        try:
            d = fitz.open(p)
            pages = d.page_count
            d.close()
        except Exception:
            continue
        if pages > 6:
            continue
        out.append((rid, n, pages, r['年级'], r['学科'], r['题干乱插°'], r['PUA%'], r['FFFD%'],
                    (r['卷名'] or '')[:46]))
c.close()

out.sort(key=lambda x: -float(x[7] or 0))
print('候选 %d 卷（B 级 / 8~25 题 / ≤6 页）：\n' % len(out))
print('%-8s %-3s %-3s %-4s %-3s %-3s %-5s %-5s %s' %
      ('卷id', '题', '页', '学科', '乱', 'PUA%', 'FFFD%', '', '卷名'))
for r in out[:20]:
    print(r[0], r[1], r[2], r[4], '乱' + str(r[5]), 'PUA' + str(r[6]), 'FFFD' + str(r[7]), r[8])
print()
print('全部卷id:', ','.join(str(r[0]) for r in out))

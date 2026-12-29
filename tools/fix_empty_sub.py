# -*- coding: utf-8 -*-
r"""fix_empty_sub.py —— 小题号后直接跟关系符（小题式子是空的）

形态：`（2） ≥1；`  `（3） ＝1．`  —— 左边该有个分式，矢量线条抽取时整个丢了。
判据：stem 里 `（数字）` 后跟**至少一个空格**再接 ≥ ≤ ＞ ＜ ＝ 或等号，
      括号前不是字母数字斜杠（排除 `f（2）＝`、`×（5）=`、分数串 `(1)/(4) =`）。
      先抹掉函数记号 `f (2)` 再匹配。
处置：出池。
默认 dry-run，出 CSV 供复核。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\小题式子空_20261205.csv'
APPLY = '--apply' in sys.argv

FN = re.compile(r'[A-Za-z]\s*[（(]\s*[0-9]+\s*[）)]')
PAT = re.compile(r'(?<![A-Za-z0-9/（(])[（(][1-9][）)][ \u3000]+[≥≤＞＜＝=]')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,r.subject "
                 "from questions q join resources r on r.id=q.resource_id "
                 "where q.pickable=1 and q.stem like '%）%'").fetchall()
hit = []
for r in rows:
    s = FN.sub('', r['stem'] or '')
    if PAT.search(s):
        hit.append(r)

print('小题式子空 %d 题 / %d 卷' % (len(hit), len(set(r['resource_id'] for r in hit))))
from collections import Counter
print(Counter(r['subject'] for r in hit).most_common())

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '科目', '题型', '题干'])
    for r in hit:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'], r['qtype'],
                    (r['stem'] or '').replace('\n', ' / ')[:220]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()
for r in hit:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
c.commit()
print('已出池 %d 题' % len(hit))
c.close()

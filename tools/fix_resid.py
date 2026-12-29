# -*- coding: utf-8 -*-
"""fix_resid.py —— 兜底：D207 删图后变空/选项不足的题出池"""
import sqlite3, json, sys
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
APPLY = '--apply' in sys.argv
ids = set()
n_empty = n_short = 0
for qid, opts, qt in c.execute("select id,options,qtype from questions where pickable=1 and qtype in ('choice','multi')"):
    try:
        ol = [str(x) for x in json.loads(opts or '[]')]
    except Exception:
        continue
    ne = [x for x in ol if x.strip()]
    if not ne:
        n_empty += 1
        ids.add(qid)
    elif not (2 <= len(ne) <= 5):
        n_short += 1
        ids.add(qid)
print('选项为空 %d，选项数异常 %d，合计 %d' % (n_empty, n_short, len(ids)))
if APPLY:
    for qid in ids:
        c.execute('update questions set pickable=0 where id=?', (qid,))
    c.commit()
    print('已出池 %d 题' % len(ids))
else:
    print('dry-run')
c.close()

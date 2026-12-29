# -*- coding: utf-8 -*-
"""fix_resid2.py —— 收尾：选项重复 / 答案越界 出池"""
import sqlite3, json, re, sys
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
APPLY = '--apply' in sys.argv
ids = set()
dup = out = 0
for qid, opts, ans, qt in c.execute("select id,options,answer,qtype from questions where pickable=1 and qtype in ('choice','multi')"):
    try:
        ol = [str(x) for x in json.loads(opts or '[]')]
    except Exception:
        continue
    ne = [x for x in ol if x.strip()]
    xs = [re.sub(r'\s+', ' ', x).strip() for x in ne]
    if len(set(xs)) < len(xs):
        dup += 1
        ids.add(qid)
        continue
    core = re.sub(r'[\s。\.、,，]', '', (ans or '')).upper()
    if core and re.fullmatch(r'[A-H]{1,6}', core) and ne and any(ord(ch) - 65 >= len(ne) for ch in core):
        out += 1
        ids.add(qid)
print('选项重复 %d，答案越界 %d，合计 %d' % (dup, out, len(ids)))
if APPLY:
    for qid in ids:
        c.execute('update questions set pickable=0, opts_bad=1 where id=?', (qid,))
    c.commit()
    print('已出池 %d 题（options 原样保留）' % len(ids))
else:
    print('dry-run')
c.close()

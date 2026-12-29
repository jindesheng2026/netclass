# -*- coding: utf-8 -*-
import os, sys
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A, db
import issue_scan
print('FILTERS 有 py_r07_tail?', 'py_r07_tail' in issue_scan.FILTERS)
items = A._review_items('R07')
print('items', len(items))
reg = db.q1('SELECT judge_sql,py_filter FROM issue_registry WHERE code=?', ('R07',))
print('py_filter', repr(reg['py_filter']))
base = reg['judge_sql'].replace('SELECT id,resource_id,stem,answer,analysis FROM questions',
                                'SELECT id FROM questions')
print('base ok?', reg['judge_sql'] != base)
try:
    rows = db.qall(base + ' AND pickable=1 ORDER BY id LIMIT 400', ())
    print('sql rows', len(rows))
except Exception as e:
    print('sql err', e)
for it in items[:5]:
    print(it['q']['id'], it['cand']['note'][:40])

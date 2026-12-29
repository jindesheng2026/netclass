# -*- coding: utf-8 -*-
"""看 R07 25 题在 build() 下的最终候选（补选项 / 出池 / 需人工）。"""
import os, sys, sqlite3, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_fixers
from issue_scan import FILTERS, DB

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()[0]).fetchall()]
fn = FILTERS['py_r07_tail']
hits = [q for q in rows if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')]

n_opt = n_drop = n_hand = 0
for i, q in enumerate(hits, 1):
    cand = review_fixers.build('R07', dict(q))
    f = cand['fields']
    if f.get('options'):
        n_opt += 1; act = '补选项'
    elif f.get('pickable') == 0:
        n_drop += 1; act = '出池(需人工)'
    else:
        n_hand += 1; act = '空'
    print('%2d #%-8s %-10s safe=%s  %s' % (i, q['id'], act, cand.get('safe'), (cand.get('note') or '')[:70]))
print('\n补选项 %d / 出池 %d / 其它 %d' % (n_opt, n_drop, n_hand))

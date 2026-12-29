# -*- coding: utf-8 -*-
"""验证 options_from_pdf 在 R07 25 题上的抽选项效果。"""
import os, sys, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_kit
from issue_scan import FILTERS, DB

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()[0]).fetchall()]
fn = FILTERS['py_r07_tail']
hits = [q for q in rows if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')]

ok = 0
for i, q in enumerate(hits, 1):
    r = review_kit.options_from_pdf(q)
    if r.get('options'):
        ok += 1
        print('%2d #%-8s 抽到：%s' % (i, q['id'], ' / '.join(r['options'])[:120]))
    else:
        print('%2d #%-8s 抽不到：%s' % (i, q['id'], r.get('why')))
print('\n可自动补选项 %d / %d' % (ok, len(hits)))

# -*- coding: utf-8 -*-
"""R07 25 题：逐题渲染原卷定位页，供人眼核对（选项是否真在卷面）。"""
import os, sys, json, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_kit
from issue_scan import FILTERS, DB

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()[0]).fetchall()]
fn = FILTERS['py_r07_tail']
hits = [q for q in rows if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')]

res = []
for i, q in enumerate(hits, 1):
    loc = review_kit.locate(q)
    pg = (loc['pages'] or [1])[0]
    f = review_kit.render_page(q['resource_id'], pg, dpi=110)
    res.append({'i': i, 'qid': q['id'], 'rid': q['resource_id'], 'page': pg, 'file': f,
                'pages': loc['pages'], 'total': loc['total']})
    print('%2d #%s p%s -> %s' % (i, q['id'], pg, f))

json.dump(res, open(os.path.join(ROOT, 'data', 'export', '_r07_pages.json'), 'w'), ensure_ascii=False, indent=1)
print('ok')

# -*- coding: utf-8 -*-
"""渲染 #2097518 / #1854934 的原卷定位页"""
import os, sys, json, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.stdout.reconfigure(encoding='utf-8')
import review_kit
D = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(D); c.row_factory = sqlite3.Row
for qid in (2097518, 1854934):
    q = dict(c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone())
    loc = review_kit.locate(q)
    print(qid, 'pages=%s total=%s exact=%s' % (loc.get('pages'), loc.get('total'), loc.get('exact')))
    r = dict(c.execute('SELECT * FROM resources WHERE id=?', (q['resource_id'],)).fetchone())
    for p in (loc.get('pages') or [])[:2]:
        fn = review_kit.render_page(q['resource_id'], p)
        print('  页图:', os.path.join(review_kit.CACHE, fn) if fn else None)

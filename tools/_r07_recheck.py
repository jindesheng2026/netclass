# -*- coding: utf-8 -*-
"""复查 20 条出池题：是不是真有能补回的文字选项（防误出池）"""
import os, sys, re, json, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.stdout.reconfigure(encoding='utf-8')
import review_kit, review_fixers

D = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(D); c.row_factory = sqlite3.Row
ids = [r[0] for r in c.execute("SELECT qid FROM _r07_bak_20261211 WHERE action='out' ORDER BY qid")]
print('出池 %d 条' % len(ids))
for qid in ids:
    q = dict(c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone())
    raw = None
    try:
        raw = review_kit._options_from_pdf(q) if hasattr(review_kit, '_options_from_pdf') else None
    except Exception as e:
        raw = 'ERR:%s' % e
    opts = review_kit.options_from_pdf(q)
    cand = review_fixers.build('R07', q)
    print('#%d  raw=%s' % (qid, (str(raw)[:120] if raw else None)))
    print('     options_from_pdf=%s  build_fields=%s' % (
        json.dumps(opts, ensure_ascii=False)[:120] if opts else None,
        list((cand.get('fields') or {}).keys())))

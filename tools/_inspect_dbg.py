# -*- coding: utf-8 -*-
"""用 flask test_client 定位 /qc/inspect/save 的 500"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import app as A
A.app.config['TESTING'] = True
A.app.config['PROPAGATE_EXCEPTIONS'] = True
qid = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')).execute(
    'SELECT id FROM questions WHERE resource_id=19098 ORDER BY seq LIMIT 1').fetchone()[0]
cl = A.app.test_client()
with cl.session_transaction() as s:
    s['uid'] = 2
    s['_fresh'] = True
try:
    r = cl.post('/qc/inspect/save', data={'qid': str(qid), 'act': 'tag', 'tag': 'ans_wrong',
                                          'note': '自检', 'has_opts': '1', 'next': '/qc/inspect?rid=19098'})
    print('status', r.status_code)
    print((r.get_data(as_text=True) or '')[:300])
except Exception:
    import traceback
    traceback.print_exc()

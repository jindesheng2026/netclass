# -*- coding: utf-8 -*-
import sys, os, traceback
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import app as A
A.app.config['TESTING'] = True
A.app.config['PROPAGATE_EXCEPTIONS'] = True
cl = A.app.test_client()
with cl.session_transaction() as s:
    s['uid'] = 2
    s['_fresh'] = True
for u in ('/qc/inspect?rid=19098',):
    try:
        r = cl.get(u)
        print(u, r.status_code)
    except Exception:
        print('----', u)
        traceback.print_exc()

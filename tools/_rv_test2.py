# -*- coding: utf-8 -*-
"""冒烟第二轮：计时 + 页图数 + 页码定位状态。"""
import os, sys, time
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A
A.app.config['TESTING'] = True
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

for code in ('R02', 'R01', 'R06'):
    t = time.time()
    rv = c.get('/qc/review?code=' + code)
    body = rv.get_data(as_text=True)
    print(code, rv.status_code, '%.1fs' % (time.time() - t), 'len', len(body),
          'cards', body.count('同意入库'),
          'big', body.count('/qc/review/page/'),
          'thumb', body.count('/qc/review/thumb/'),
          '定位', body.count('页码已定位'),
          '未定', body.count('页码未定'))
    if rv.status_code != 200:
        i = body.find('Traceback')
        print(body[max(0, i - 200):i + 600])

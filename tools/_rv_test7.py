# -*- coding: utf-8 -*-
"""复核第二轮：rescan 路由、count 接口、页面按钮。"""
import os, sys, time
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A
A.app.config['TESTING'] = True
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

rv = c.get('/qc/review?code=R07')
b = rv.get_data(as_text=True)
print('R07 页', rv.status_code, '重扫按钮', b.count('全库重扫本类'), 'cards', b.count('同意入库'))

rv = c.post('/qc/review/rescan', data={'code': 'R07'}, follow_redirects=False)
print('rescan', rv.status_code, rv.headers.get('Location'))
rv = c.get('/qc/review?code=R07')
b = rv.get_data(as_text=True)
print('rescan flash 出现', '已在后台重扫' in b)
time.sleep(1)
rv = c.post('/qc/review/count', data={'code': 'R07'})
print('count', rv.get_json())

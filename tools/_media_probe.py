# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
r = c.get('/media/731505/p731505_p28_2.png')
print('media ->', r.status_code, r.headers.get('Content-Type'), len(r.data))

# 试卷页
r2 = c.get('/paper/731505')
h = r2.get_data(as_text=True)
print('paper ->', r2.status_code, len(h), '含该图:', 'p731505_p28_2.png' in h)
# 未登录（买家/游客）路径
c2 = A.app.test_client()
r3 = c2.get('/media/731505/p731505_p28_2.png')
print('未登录 media ->', r3.status_code, len(r3.data))

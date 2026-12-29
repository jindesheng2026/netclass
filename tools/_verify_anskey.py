# -*- coding: utf-8 -*-
"""答案卷标记后的页面与闸门验收"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import app as A
import ingest

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

r1 = c.get('/library?q=%E8%AE%A1%E7%AE%971000')
h1 = r1.get_data(as_text=True)
print('library 搜「计算1000」:', r1.status_code, '| 答案卷 badge：', h1.count('答案卷 · 仅作答案对照'))

r2 = c.get('/paper/53640')
h2 = r2.get_data(as_text=True)
print('/paper/53640:', r2.status_code, '| 长度', len(h2))

r3 = c.post('/paper/53640/parse', follow_redirects=True)
h3 = r3.get_data(as_text=True)
print('POST 重解析 53640:', r3.status_code, '| 拦截提示：', '已标为答案卷' in h3)

print('\ningest.parse_one(53640) 直接调用：')
print(' ', ingest.parse_one(53640))

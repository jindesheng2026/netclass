# -*- coding: utf-8 -*-
import re, sys
sys.path.insert(0, r'E:\jin\netclass')
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
r = c.get('/q/1845514')
html = r.get_data(as_text=True)
print('status', r.status_code, 'len', len(html))
for m in re.finditer(r'<img[^>]+>', html):
    print(m.group(0)[:300])
i = html.find('所得到的平面图形都相同')
print('\n--- 题干附近 ---')
print(html[i - 200:i + 700] if i > 0 else '没找到题干')
j = html.find('俯视图中有')
print('\n--- 解析附近 ---')
print(html[j - 300:j + 900] if j > 0 else '没找到解析')

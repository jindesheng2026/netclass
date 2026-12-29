# -*- coding: utf-8 -*-
"""渲染两题页面，看题干/答案区实际呈现"""
import os
import re
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
for qid in (1700868, 1752126):
    r = c.get('/q/%d' % qid)
    html = r.get_data(as_text=True)
    print('=' * 90, qid, r.status_code)
    m = re.search(r'<div class="qstem.*?</div>\s*</div>', html, re.S)
    if not m:
        m = re.search(r'stem.{0,3000}', html, re.S)
    txt = m.group(0) if m else html[:1200]
    print(re.sub(r'<[^>]+>', '|', txt)[:1400])
    for kw in (u'答案', u'60π', u'1/3'):
        if kw in html:
            idx = html.find(kw)
            print('>> 出现', kw, '：', re.sub(r'<[^>]+>', '|', html[max(0, idx - 200):idx + 200])[:400])

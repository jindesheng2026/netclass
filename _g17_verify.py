# -*- coding: utf-8 -*-
"""D440 验收：两题页面 + Golden + 基线"""
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import golden
import app

print('--- 页面 ---')
c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
for qid in (1700868, 1752126):
    r = c.get('/q/%d' % qid)
    html = r.get_data(as_text=True)
    i = html.find('qstem')
    frag = html[i:i + 400]
    print('/q/%d %s  %s' % (qid, r.status_code, frag[frag.find('>') + 1:frag.find('</div>')][:120].replace('\n', ' ')))

print('--- Golden ---')
golden.check_truth()
golden.check_base()

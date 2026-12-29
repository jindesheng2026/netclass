# -*- coding: utf-8 -*-
"""D438 验收：渲染 + Golden 真值 + 基线差异"""
import os
import sys
import re
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
os.environ.setdefault('FLASK_ENV', 'production')
import app as A
import golden

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

for qid in (1763644, 176413, 857915):
    r = c.get('/q/%d' % qid)
    html = r.data.decode('utf-8', 'ignore')
    sups = re.findall(r'<sup>[^<]*</sup>', html)
    subs = re.findall(r'<sub>[^<]*</sub>', html)
    print('#%d 状态 %s  sup=%s sub=%s' % (qid, r.status_code, sups[:4], subs[:4]))

print()
golden.check_truth()
print()
golden.check_base()

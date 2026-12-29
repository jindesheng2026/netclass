# -*- coding: utf-8 -*-
"""验收：修好的 #1845514 + 真缺图的 #1152216"""
import re, sys
sys.path.insert(0, r'E:\jin\netclass')
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
for qid in (1845514, 1152216):
    r = c.get('/q/%d' % qid)
    h = r.get_data(as_text=True)
    print('\n=== /q/%d  status=%s len=%d ===' % (qid, r.status_code, len(h)))
    print('  含〔缺图〕:', '〔缺图〕' in h)
    print('  img 数:', len(re.findall(r'<img', h)))
    for k in ('答案：', '解析：'):
        i = h.find(k)
        if i > 0:
            seg = re.sub(r'<[^>]+>', '', h[i:i + 220])
            print('  %s %s' % (k, seg[:150].replace('\n', ' ')))

# -*- coding: utf-8 -*-
"""页面复验：解析字段修过/补全/搬图的题，页面不得出现裸【IMG，且图要能 200"""
import re, sys, requests
B = 'http://127.0.0.1:8000'
S = requests.Session()
r = S.post(B + '/login', data={'u': 'web_t', 'p': 'zhycsz59'}, allow_redirects=True, timeout=20)
print('登录', r.status_code, r.url)

QIDS = [1692099, 85207, 79712, 152993, 175049, 246827]
for qid in QIDS:
    p = S.get('%s/q/%d' % (B, qid), timeout=30)
    html = p.text
    raw = len(re.findall(r'【IMG', html))
    imgs = re.findall(r'<img[^>]+src="(/media/[^"]+)"', html)
    bad = 0
    for src in imgs[:6]:
        rr = S.get(B + src, timeout=15)
        bad += 1 if rr.status_code != 200 else 0
    print('题 %d 状态 %d 裸标记 %d 图 %d 张 404 张 %d' % (qid, p.status_code, raw, len(imgs), bad))

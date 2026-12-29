# -*- coding: utf-8 -*-
"""分页 + 补选项渲染的线上自检。"""
import os, sys, re, time, requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from flask.sessions import SecureCookieSessionInterface
import app as A

ck = {'session': SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})}
B = 'http://127.0.0.1:8000'

for url in ('/qc/review?code=R07', '/qc/review?code=R07&start=10', '/qc/review?code=R07&start=20'):
    t0 = time.time()
    r = requests.get(B + url, cookies=ck, timeout=120)
    ids = re.findall(r'id="q(\d+)"', r.text)
    print('%s -> %s %.2fs  %d 条  %s' % (url, r.status_code, time.time() - t0, len(ids), ids))
    print('   含“补回选项”：%s   下一批链接：%s' % ('补回选项' in r.text, '下一批' in r.text))

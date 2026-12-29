# -*- coding: utf-8 -*-
"""重启后线上自检：count 接口 / rescan 路由 / 检查页 200"""
import requests, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask.sessions import SecureCookieSessionInterface

os.environ.setdefault('FLASK_ENV', 'production')
import app as A

s = SecureCookieSessionInterface().get_signing_serializer(A.app)
ck = {'session': s.dumps({'uid': 2, '_fresh': True})}
B = 'http://127.0.0.1:8000'

r = requests.post(B + '/qc/review/count', data={'code': 'R07'}, cookies=ck, timeout=30)
print('count R07 ->', r.status_code, r.text[:300])

r = requests.get(B + '/qc/review?code=R07', cookies=ck, timeout=30)
print('page R07 ->', r.status_code, 'len', len(r.text))

r = requests.post(B + '/qc/review/rescan', data={'code': 'R02'}, cookies=ck, timeout=20)
print('rescan POST ->', r.status_code, r.text[:200], '(302/200=ok, 404=missing)')

# -*- coding: utf-8 -*-
import os
import re
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app
import requests
from flask import session

with app.app.test_request_context('/'):
    session['uid'] = 2
    cookie = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
for qid in (1258189, 1696682):
    html = requests.get('http://127.0.0.1:8000/q/%d' % qid,
                        cookies={'session': cookie}, timeout=60).text
    print('=== /q/%d 服务返回 ===' % qid)
    styles = re.findall(r'<img[^>]*src="([^"]+)"[^>]*?style="([^"]*)"', html)
    for s in styles[:8]:
        print('  ', s[0].rsplit('/', 1)[-1], '=>', s[1][:80])

# -*- coding: utf-8 -*-
r"""page_check_738216.py —— 页面验证"""
import requests, re
s = requests.Session()
r = s.post('http://127.0.0.1:8000/login', data={'username': 'web_t', 'password': 'zhycsz59'})
print('login:', r.status_code, r.url)
for u in ('/calc', '/paper/738216', '/q/1959167', '/q/1959163', '/q/1959144', '/q/1959160'):
    try:
        rr = s.get('http://127.0.0.1:8000' + u, timeout=30)
        txt = rr.text
        bad = [k for k in ('瑾言', '微微微', '&#20445;') if k in txt]
        print('  %-16s %s  len=%d  异常关键词=%s' % (u, rr.status_code, len(txt), bad))
    except Exception as e:
        print('  %-16s ERR %s' % (u, e))

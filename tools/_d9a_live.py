# -*- coding: utf-8 -*-
"""真实站点实测：用 test_client 以已登录身份取 /q/13577 页面，检查公式图渲染"""
import os, re, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A, db

uid = db.q1("SELECT id FROM users ORDER BY id LIMIT 1")['id']
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = uid

for url in ('/q/13577', '/paper/31777', '/q/1718746'):
    r = c.get(url)
    h = r.get_data(as_text=True)
    imgs = re.findall(r'<img class="q-img[^"]*"[^>]*style="([^"]*)"', h)
    miss = h.count('〔缺图〕')
    # 统计各类高度
    cnt = {}
    for st in imgs:
        m = re.search(r'max-height:([^;"]+)', st)
        key = m.group(1) if m else ('height:' + (re.search(r'height:([^;]+)', st).group(1) if re.search(r'height:([^;]+)', st) else '?'))
        cnt[key] = cnt.get(key, 0) + 1
    print(url, 'HTTP', r.status_code, 'len', len(h), 'img', len(imgs), '缺图', miss)
    print('  高度分布:', sorted(cnt.items(), key=lambda x: -x[1])[:8])
    if url == '/q/13577':
        open(os.path.join(BASE, 'data', 'export', 'd9a_live_q13577.html'), 'w', encoding='utf-8').write(h)

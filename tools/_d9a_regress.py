# -*- coding: utf-8 -*-
"""渲染改动后回归：关键页面 + 非公式卷对比"""
import os, re, sys, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A, db

uid = db.q1("SELECT id FROM users ORDER BY id LIMIT 1")['id']
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = uid

URLS = ['/', '/home', '/library', '/paper/31777', '/q/13577', '/q/13578',
        '/paper/733897', '/q/1709742', '/drill', '/teacher']

bad = []
for u in URLS:
    r = c.get(u)
    t = r.get_data(as_text=True)
    flag = 'OK' if r.status_code == 200 else 'FAIL %d' % r.status_code
    print('%-14s %-8s len=%d' % (u, flag, len(t)))
    if r.status_code != 200:
        bad.append(u)
    if 'Traceback' in t or 'Internal Server Error' in t:
        bad.append(u + '(异常文本)')

# 抽 3 卷非公式卷：图应保持原档
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
rows = con.execute("""SELECT resource_id, id FROM questions WHERE stem LIKE '%【IMG:%'
  AND (length(stem)-length(replace(stem,'【IMG:','')))/6 BETWEEN 2 AND 5 LIMIT 40""").fetchall()
n_f = 0
sample_q = []
with A.app.test_request_context():
    for rid, qid in rows[:12]:
        stem = con.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
        html = str(A.render_q(stem, str(rid)))
        if '1.55em' in html or '2.5em' in html:
            n_f += 1
            sample_q.append((rid, qid))
print('\n1~5 图题抽样 12：出现公式档', n_f, sample_q[:3], '（图数<6 不应命中）')
print('异常页面:', bad or '无')
con.close()

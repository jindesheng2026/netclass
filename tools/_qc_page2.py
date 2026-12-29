# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
import app as A

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
q = con.execute("SELECT qid FROM quality_flags WHERE flag='ans_paper' LIMIT 1").fetchone()[0]
print('样例 ans_paper 题', q)

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
for url in ('/qc', '/q/%d' % q, '/q/1018', '/q/8'):
    r = c.get(url)
    body = r.get_data(as_text=True)
    marks = [k for k in ('答案文件卷', '质检', '题干吞题', 'badge') if k in body]
    print('%s -> %s  长度 %d  命中 %s' % (url, r.status_code, len(body), marks))
r = c.get('/qc')
print('质检页含「答案文件卷」:', '答案文件卷' in r.get_data(as_text=True))

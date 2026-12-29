# -*- coding: utf-8 -*-
import sys, re, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
r = c.get('/q/1842233')
h = r.get_data(as_text=True)
print('status', r.status_code, 'len', len(h))
print('含「答案文件卷」badge:', '答案文件卷' in h)
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('pickable:', con.execute('SELECT pickable FROM questions WHERE id=1842233').fetchone()[0])
print('flags:', con.execute("SELECT flag,sev,detail FROM quality_flags WHERE qid=1842233").fetchall())
i = h.find('答案文件卷')
print('\n页面片段:', re.sub(r'<[^>]+>', ' ', h[max(0, i - 260):i + 120]).strip()[:320])

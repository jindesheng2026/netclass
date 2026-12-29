# -*- coding: utf-8 -*-
import requests
s = requests.Session()
r = s.post('http://127.0.0.1:8000/login', data={'username':'web_t','password':'zhycsz59'}, timeout=20)
print("登录", r.status_code)
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
qid, = c.execute("select q.id from questions q join resources r on r.id=q.resource_id where r.subject='语文' and q.pickable=1 limit 1").fetchone()
print("抽语文题", qid)
r = s.get('http://127.0.0.1:8000/q/%d' % qid, timeout=60)
print("题目页", r.status_code, len(r.text))
r = s.get('http://127.0.0.1:8000/', timeout=30)
print("首页", r.status_code, len(r.text))
c.close()

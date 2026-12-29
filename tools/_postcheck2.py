# -*- coding: utf-8 -*-
import requests, sqlite3, json, os
s = requests.Session()
print("登录", s.post('http://127.0.0.1:8000/login', data={'username':'web_t','password':'zhycsz59'}, timeout=20).status_code)
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
row = c.execute("""select q.id, q.resource_id, q.images from questions q where q.images not in ('','[]')
  and q.pickable=1 order by random() limit 1""").fetchone()
qid, rid, imgs = row
fn = json.loads(imgs)[0]
r = s.get('http://127.0.0.1:8000/q/%d' % qid, timeout=60)
print("题目页 #%s 卷%s 图%s -> %d" % (qid, rid, fn, r.status_code))
r2 = s.get('http://127.0.0.1:8000/media/%s/%s' % (rid, fn), timeout=60)
print("图片 -> %d %s %d bytes" % (r2.status_code, r2.headers.get('content-type'), len(r2.content)))
print("首页", s.get('http://127.0.0.1:8000/', timeout=30).status_code)
c.close()

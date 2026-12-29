# -*- coding: utf-8 -*-
"""冒烟第三轮：首屏速度、locate 接口、页图、缩略图、复核接口。"""
import os, sys, time
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A, db
A.app.config['TESTING'] = True
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

for code in ('R02', 'R01', 'R06', 'R07'):
    t = time.time()
    rv = c.get('/qc/review?code=' + code)
    print(code, rv.status_code, '%.2fs' % (time.time() - t), 'cards', rv.get_data(as_text=True).count('同意入库'))

q = db.q1("SELECT id,resource_id FROM questions WHERE resource_id=44505 LIMIT 1")
t = time.time()
rv = c.get('/qc/review/locate?qid=%d' % q['id'])
d = rv.get_json()
print('locate', rv.status_code, '%.2fs' % (time.time() - t), d)

if d.get('pages'):
    p = d['pages'][0]
    t = time.time()
    rv = c.get('/qc/review/page/%d/%d.png' % (q['resource_id'], p))
    print('page img', rv.status_code, '%.2fs' % (time.time() - t), len(rv.data), 'bytes')
    rv = c.get('/qc/review/thumb/%d/1.png' % q['resource_id'])
    print('thumb', rv.status_code, len(rv.data), 'bytes')

rv = c.get('/qc/review/count', data={'code': 'R02'}) if False else None
rv = c.post('/qc/review/count', data={'code': 'R02'})
print('count R02', rv.get_json())

rv = c.get('/qc')
print('/qc', rv.status_code, 'review入口', rv.get_data(as_text=True).count('/qc/review?code='))

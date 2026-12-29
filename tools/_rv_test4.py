# -*- coding: utf-8 -*-
"""检查界面端到端：R07 页、locate、同意入库、备份、回滚。"""
import os, sys, json, time
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A, db, review_fixers
A.app.config['TESTING'] = True
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

for code in ('R07', 'R08'):
    t = time.time()
    rv = c.get('/qc/review?code=' + code)
    b = rv.get_data(as_text=True)
    print(code, rv.status_code, '%.2fs' % (time.time() - t), 'cards', b.count('同意入库'),
          '候选说明', '没有在库的题' in b)

q = db.q1("SELECT * FROM questions WHERE id=1562580")
print('目标题', q['id'], q['qtype'], 'pick', q['pickable'], 'opts', (q['options'] or '')[:40])
print('候选', review_fixers.build('R07', dict(q)))

if q['resource_id']:
    rv = c.get('/qc/review/locate?qid=1562580')
    print('locate', rv.get_json())

# 同意入库
rv = c.post('/qc/review/apply', data={'qid': 1562580, 'code': 'R07'}, follow_redirects=False)
print('apply status', rv.status_code, 'loc', rv.headers.get('Location'))
n = db.q1('SELECT pickable,options FROM questions WHERE id=1562580')
print('写后 pickable', n['pickable'], 'options', (n['options'] or '')[:40])
bak = db.q1("SELECT * FROM _review_bak WHERE qid=1562580 ORDER BY id DESC LIMIT 1")
print('备份', bak['code'], bak['note'][:40], '| old', bak['old_fields'][:60])
log = db.q1("SELECT action,detail FROM q_review_log WHERE qid=1562580 ORDER BY id DESC LIMIT 1")
print('日志', log['action'], log['detail'][:40])

# 回滚
old = json.loads(bak['old_fields'])
sets = ', '.join('%s=?' % k for k in old)
db.execute('UPDATE questions SET %s WHERE id=1562580' % sets, tuple(old.values()) + (1562580,))
print('已回滚', db.q1('SELECT pickable FROM questions WHERE id=1562580')['pickable'])

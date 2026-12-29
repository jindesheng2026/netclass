# -*- coding: utf-8 -*-
"""收尾测试：R07/R06/R02 页面出题数、R06 名单可用、并回滚 1562580 的实验写入。"""
import os, sys, json
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A, db
A.app.config['TESTING'] = True
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

for code in ('R01', 'R02', 'R06', 'R07', 'R08'):
    rv = c.get('/qc/review?code=' + code)
    b = rv.get_data(as_text=True)
    print(code, rv.status_code, 'cards', b.count('同意入库'), 'empty' if '没有在库的题' in b else '')

print('名单 R06', len(A._list_ids('R06_题干图含答案_20261210.csv')))
q = db.q1('SELECT pickable FROM questions WHERE id=1562580')
print('1562580 现在 pickable', q['pickable'])
bak = db.q1("SELECT old_fields FROM _review_bak WHERE qid=1562580 ORDER BY id DESC LIMIT 1")
if bak:
    old = json.loads(bak['old_fields'])
    sets = ', '.join('%s=?' % k for k in old)
    db.execute('UPDATE questions SET ' + sets + ' WHERE id=1562580', tuple(old.values()))
    print('回滚后 pickable', db.q1('SELECT pickable FROM questions WHERE id=1562580')['pickable'])

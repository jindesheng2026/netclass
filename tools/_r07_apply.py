# -*- coding: utf-8 -*-
"""线上端到端：R07 检查页首屏计时 + 对 #2115451 点同意（补选项），核库后回滚。"""
import os, sys, json, time, sqlite3, requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from flask.sessions import SecureCookieSessionInterface
import app as A

ck = {'session': SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})}
B = 'http://127.0.0.1:8000'
DBP = os.path.join(ROOT, 'data', 'app.db')

t0 = time.time()
r = requests.get(B + '/qc/review?code=R07', cookies=ck, timeout=60)
print('页面 %s  耗时 %.2fs  长度 %d' % (r.status_code, time.time() - t0, len(r.text)))

def q(qid):
    c = sqlite3.connect(DBP); c.row_factory = sqlite3.Row
    row = c.execute('SELECT id,pickable,options FROM questions WHERE id=?', (qid,)).fetchone()
    c.close()
    return dict(row) if row else None

QID = 2115451
print('改前：', q(QID))
t0 = time.time()
r = requests.post(B + '/qc/review/apply', data={'qid': QID, 'code': 'R07'}, cookies=ck, timeout=120, allow_redirects=True)
print('apply %s  %.2fs' % (r.status_code, time.time() - t0))
print('改后：', q(QID))

c = sqlite3.connect(DBP); c.row_factory = sqlite3.Row
log = c.execute("SELECT code,action,detail,at FROM q_review_log WHERE qid=? ORDER BY rowid DESC LIMIT 1", (QID,)).fetchone()
print('日志：', dict(log) if log else None)
bak = c.execute("SELECT id,old_fields,new_fields,note FROM _review_bak WHERE qid=? ORDER BY rowid DESC LIMIT 1", (QID,)).fetchone()
print('备份：', dict(bak) if bak else None)
if bak:
    old = json.loads(bak['old_fields'])
    sets = ', '.join('%s=?' % k for k in old)
    c.execute('UPDATE questions SET %s WHERE id=?' % sets, tuple(old.values()) + (QID,))
    c.commit()
    print('已回滚 ->', q(QID))
c.close()

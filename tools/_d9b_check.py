# -*- coding: utf-8 -*-
"""处置后复核：可抽题数、卷状态、页面回归"""
import os, sys, re, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A, db
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

print('总题', cur.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print('可抽(pickable=1 & dup_of 无关)', cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print('txt_bad=1', cur.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0])
print('答案段标记', cur.execute("SELECT COUNT(*) FROM questions WHERE txt_reason LIKE '%答案段%' OR txt_reason LIKE '%第N天%'").fetchone()[0])

print('\n#13577:', dict(zip(['id', 'len_stem', 'len_ana', 'has_answer', 'pickable', 'txt_bad'],
      cur.execute("SELECT id, length(stem), length(analysis), has_answer, pickable, txt_bad FROM questions WHERE id=13577").fetchone())))
print('#13578:', dict(zip(['id', 'len_stem', 'len_ana', 'has_answer', 'pickable', 'txt_bad'],
      cur.execute("SELECT id, length(stem), length(analysis), has_answer, pickable, txt_bad FROM questions WHERE id=13578").fetchone())))
print('#18863:', dict(zip(['id', 'len_stem', 'len_ana', 'pickable'],
      cur.execute("SELECT id, length(stem), length(analysis), pickable FROM questions WHERE id=18863").fetchone())))

uid = db.q1("SELECT id FROM users ORDER BY id LIMIT 1")['id']
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = uid
for u in ('/q/13577', '/paper/31777', '/q/18863', '/paper/31795', '/library', '/drill'):
    r = c.get(u)
    print('%-14s HTTP %d len %d' % (u, r.status_code, len(r.get_data())))
con.close()

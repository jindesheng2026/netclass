# -*- coding: utf-8 -*-
r"""gate_one.py —— 用 pick_questions 的完整 WHERE 精确统计某卷可用题数"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
import app, pick_rules

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)

gcond, gargs = app.grade_cond('八年级')
where = [gcond or '1=0', "r.subject=?", "q.has_answer=1", "r.dup_of IS NULL",
         "q.stem NOT LIKE '（题干缺失%'", "(r.quality>=45 OR r.quality IS NULL)"]
where += app.junk_where()
sql = ("select q.id,q.seq from questions q join resources r on q.resource_id=r.id where "
       + ' and '.join(where) + " and q.resource_id=? order by q.seq")
args = tuple(gargs + ['数学', 738216])

print('=== 738216 在 pick_questions 完整条件下的可用题 ===')
rows = c.execute(sql, args).fetchall()
print('可用题数:', len(rows))
print('题号:', [r[1] for r in rows])

print('\n=== 逐题看被哪条挡住（若有）===')
allq = c.execute("select id,seq,pickable,has_answer from questions where resource_id=? order by seq", (738216,)).fetchall()
ok = set(r[0] for r in rows)
for qid, seq, pk, ha in allq:
    if qid not in ok:
        print('  #%d seq%d pickable=%s has_answer=%s' % (qid, seq, pk, ha))

print('\n=== 对照：同卷题若把 pool_block 调回 active=1 ===')
c.execute("update pool_block set active=1 where rid=?", (738216,))
c.commit()
print('  active=1 后可用题数:', len(c.execute(sql, args).fetchall()))
c.execute("update pool_block set active=0 where rid=?", (738216,))
c.commit()
print('  已恢复 active=0，可用题数:', len(c.execute(sql, args).fetchall()))
c.close()

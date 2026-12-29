# -*- coding: utf-8 -*-
r"""release_check.py —— 738216 放行 + 回池验证"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
import app

DB = r'E:\jin\netclass\data\app.db'
RID = 738216

c = sqlite3.connect(DB)
print('=== 1. 放行前 ===')
print('pool_block:', c.execute("select rid,level,active from pool_block where rid=?", (RID,)).fetchall())

c.execute("update pool_block set active=0 where rid=?", (RID,))
c.commit()
print('已置 active=0，影响', c.execute("select count(*) from pool_block where rid=? and active=0", (RID,)).fetchone()[0], '行')

print('\n=== 2. 全库「瑾言 / 教思考 / 提分快」残留 ===')
for pat in ('%瑾言%', '%教思考%', '%提分快%'):
    n = c.execute("select count(*) from questions where stem like ? or options like ? or analysis like ?",
                  (pat, pat, pat)).fetchone()[0]
    print('  %-10s %d 题' % (pat, n))
    if n:
        for r in c.execute("select q.id,q.resource_id,substr(q.stem,1,60) from questions q "
                           "where q.stem like ? or q.options like ? or q.analysis like ? limit 5",
                           (pat, pat, pat)):
            print('      #%d 卷%d %s' % r)

print('\n=== 3. 卷内题数 / 可组卷 ===')
print('  total:', c.execute("select count(*) from questions where resource_id=?", (RID,)).fetchone()[0])
print('  pickable:', c.execute("select count(*) from questions where resource_id=? and pickable=1", (RID,)).fetchone()[0])
c.close()

print('\n=== 4. 走业务函数 pick_questions (user_id=1) ===')
n = 0
for g in ('八年级',):
    for subj in ('数学',):
        qs = app.pick_questions(1, g, subj, None, 60, strict=False)
        hit = [x for x in qs if x['resource_id'] == RID]
        print('  grade%s %s: 抽 %d 题，命中本卷 %d 题 %s'
              % (g, subj, len(qs), len(hit), [x['seq'] for x in hit]))
        n += len(hit)
print('  合计命中', n)

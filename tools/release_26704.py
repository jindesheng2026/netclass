# -*- coding: utf-8 -*-
r"""release_26704.py —— 26704 放行 + 回池 + 页面验证"""
import sqlite3, sys, requests
sys.path.insert(0, r'E:\jin\netclass')
import app

DB = r'E:\jin\netclass\data\app.db'
RID = 26704
c = sqlite3.connect(DB)

print('=== 1. 闸状态 ===')
print('  前:', c.execute("select rid,level,active from pool_block where rid=?", (RID,)).fetchall())
c.execute("update pool_block set active=0 where rid=?", (RID,))
c.commit()
print('  后:', c.execute("select rid,level,active from pool_block where rid=?", (RID,)).fetchall())

print('\n=== 2. 用 pick_questions 完整条件数本卷可用题 ===')
g, a_ = app.grade_cond('八年级')
where = [g or '1=0', "r.subject=?", "q.has_answer=1", "r.dup_of IS NULL",
         "q.stem NOT LIKE '（题干缺失%'", "(r.quality>=45 OR r.quality IS NULL)"] + app.junk_where()
sql = ("select q.seq from questions q join resources r on q.resource_id=r.id where "
       + ' and '.join(where) + " and q.resource_id=? order by q.seq")
rows = c.execute(sql, tuple(a_ + ['数学', RID])).fetchall()
print('  可用题 %d/22，题号 %s' % (len(rows), [x[0] for x in rows]))

print('\n=== 3. 开关对照 ===')
c.execute("update pool_block set active=1 where rid=?", (RID,)); c.commit()
print('  active=1 时可用:', len(c.execute(sql, tuple(a_ + ['数学', RID])).fetchall()))
c.execute("update pool_block set active=0 where rid=?", (RID,)); c.commit()
print('  恢复 active=0 时可用:', len(c.execute(sql, tuple(a_ + ['数学', RID])).fetchall()))
c.close()

print('\n=== 4. 页面 ===')
s = requests.Session()
s.post('http://127.0.0.1:8000/login', data={'username': 'web_t', 'password': 'zhycsz59'})
for u in ('/calc', '/paper/26704', '/q/2075047', '/q/1198471', '/q/1198488'):
    try:
        rr = s.get('http://127.0.0.1:8000' + u, timeout=30)
        bad = [k for k in ('瑾言', '&#20445;', '【IMG') if k in rr.text]
        has_img = rr.text.count('<img')
        print('  %-14s %s len=%-6d img=%-2d 异常=%s' % (u, rr.status_code, len(rr.text), has_img, bad))
    except Exception as e:
        print('  %-14s ERR %s' % (u, e))

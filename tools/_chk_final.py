# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
gc, ga = A.grade_cond('初中')
SQL = ("select count(*) n from questions q join resources r on r.id=q.resource_id "
       "where (" + gc + ") and r.subject=? and q.has_answer=1 and q.is_final=1")
for sub in ('数学', '化学', '物理'):
    t = c.get('/challenge?grade=初中&subject=%s' % sub).get_data(as_text=True)
    m = re.search(r'当前范围压轴题：(\d+) 道', t)
    n = A.db.q1(SQL, tuple(ga) + (sub,))['n']
    print(sub, '页面', m.group(1) if m else '未匹配', '| 库内压轴', n)

d = A.db.qall('select id,user_id,title,created_at from paper_drafts order by id')
print('残留草稿 %d 张：' % len(d))
for x in d:
    print('  #%s 用户%s %s %s' % (x['id'], x['user_id'], x['created_at'][:16], x['title'][:24]))

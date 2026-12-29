# -*- coding: utf-8 -*-
"""质检总览页 + 题页 badge 的渲染验收"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import sqlite3
import app as A
import db

tid = db.q1("SELECT id FROM users WHERE role='teacher' ORDER BY id LIMIT 1")
print('teacher id =', dict(tid) if tid else None)

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = tid['id']

r = c.get('/qc')
print('GET /qc ->', r.status_code, len(r.data))
h = r.data.decode('utf-8', 'ignore')
for kw in ('题库质检总览', '按毛病分布', '题干吞题', '最近发现批次', '出池题的学科分布'):
    print('  ', kw, kw in h)

# 找一道带台账标记的题，验页面 badge
q = db.q1("""SELECT q.id, f.flag FROM quality_flags f JOIN questions q ON q.id=f.qid
             WHERE f.active=1 ORDER BY f.sev, q.id LIMIT 1""")
print('sample qid =', dict(q) if q else None, 'flag =', q['flag'] if q else None)
r2 = c.get('/q/%d' % q['id'])
print('GET /q/%d ->' % q['id'], r2.status_code, len(r2.data))
h2 = r2.data.decode('utf-8', 'ignore')
print('  badge 出现:', 'badge' in h2, '| 台账中文名出现:', any(
    cn in h2 for cn in ('题干吞题', '题干空/残', '解析残片', '答案即题干', '字体塌陷',
                       '选项混入题干', '选项缺失', '缺图', '与原卷对不上', '题干悬空',
                       '页脚水印', '题干超长', '答案空括号', '解析混入')))

# 无标记的题（确保不误报）
q2 = db.q1("""SELECT id FROM questions WHERE pickable=1 AND id NOT IN
              (SELECT qid FROM quality_flags WHERE active=1) LIMIT 1""")
if q2:
    r3 = c.get('/q/%d' % q2['id'])
    print('clean qid=%d ->' % q2['id'], r3.status_code)

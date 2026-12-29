# -*- coding: utf-8 -*-
"""第四层验收：q_view 短题干提示 / 异步定位 / 页图 / 组卷预览块"""
import sys, json, sqlite3, time
sys.path.insert(0, r'E:\jin\netclass')

DB = r'E:\jin\netclass\data\app.db'
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
teacher = conn.execute("SELECT id,name FROM users WHERE role='teacher' ORDER BY id LIMIT 1").fetchone()
print('teacher:', dict(teacher) if teacher else None)
qs = conn.execute("""
 SELECT q.id,q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.pickable=1 AND r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')
   AND length(trim(q.stem))<12 ORDER BY q.id DESC LIMIT 2""").fetchall()
print('样本题:', [dict(x) for x in qs])

import app as A
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = teacher['id']

ok = []

# 1) 题目详情页：短题干提示 + 定位按钮
r = c.get('/q/%d' % qs[0]['id'])
html = r.get_data(as_text=True)
ok.append(('q_view 200', r.status_code == 200))
ok.append(('q_view 有短题干块', '题干较简' in html))
ok.append(('q_view 有定位按钮', 'orig-locate' in html and 'data-qid="%d"' % qs[0]['id'] in html))

# 2) 异步定位接口
t = time.time()
r = c.get('/qc/review/locate?qid=%d' % qs[0]['id'])
d = r.get_json()
dt = time.time() - t
ok.append(('locate ok', bool(d.get('ok')) and bool(d.get('pages'))))
print('   locate:', d, '%.2fs' % dt)

# 3) 原卷页图
if d.get('pages'):
    r = c.get('/qc/review/page/%d/%d.png' % (qs[0]['resource_id'], d['pages'][0]))
    ok.append(('page png 200', r.status_code == 200 and 'image/png' in (r.headers.get('Content-Type') or '')))
    print('   page:', r.status_code, r.headers.get('Content-Type'), len(r.data), 'bytes')

# 4) 组卷预览：临时 draft
did = conn.execute("""INSERT INTO paper_drafts(user_id,title,grade,subject,config,question_ids,created_at)
 VALUES(?,?,?,?,?,?,datetime('now','localtime'))""",
 (teacher['id'], '第四层验收', '九年级', '数学',
  json.dumps({'mode': 'paper'}), json.dumps([q['id'] for q in qs]),)).lastrowid
conn.commit()
r = c.get('/practice/draft/%d' % did)
html = r.get_data(as_text=True)
ok.append(('preview 200', r.status_code == 200))
ok.append(('preview 有短题干块', '题干较简' in html))
ok.append(('preview 有定位按钮', 'orig-locate' in html))
conn.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
conn.commit()

print()
for k, v in ok:
    print(('PASS ' if v else 'FAIL ') + k)
print('全部通过' if all(v for _, v in ok) else '有失败项')

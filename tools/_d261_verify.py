# -*- coding: utf-8 -*-
"""D261 验收：31535 回填后页面与统计"""
import sys, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import app

c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
r = c.get('/paper/31535')
html = r.get_data(as_text=True)
print('/paper/31535 ->', r.status_code, '页面含「答案」', '答案' in html, '长度', len(html))

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
x = con.execute('SELECT question_count, answer_count FROM resources WHERE id=31535').fetchone()
print('resources: question_count=%s answer_count=%s' % (x['question_count'], x['answer_count']))
q = con.execute('SELECT seq, answer, has_answer, pickable FROM questions WHERE resource_id=31535 AND seq=10').fetchone()
print('抽检 seq10: answer=%r has_answer=%s pickable=%s' % (q['answer'], q['has_answer'], q['pickable']))
print('该卷池内题数: %d' % con.execute(
    'SELECT COUNT(*) FROM questions WHERE resource_id=31535 AND pickable=1').fetchone()[0])

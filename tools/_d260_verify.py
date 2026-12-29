# -*- coding: utf-8 -*-
"""D260 验收：受影响卷页面与统计"""
import sys, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import app

c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
for rid in (44506, 42190, 51394):
    r = c.get('/paper/%d' % rid)
    html = r.get_data(as_text=True)
    x = con.execute('SELECT name, question_count, answer_count FROM resources WHERE id=?', (rid,)).fetchone()
    print('rid %-6s %s -> %s  question_count=%s answer_count=%s 含占位文本 %s' % (
        rid, r.status_code, 'OK', x['question_count'], x['answer_count'], '题干缺失' in html))

print('\n全库: 总 %d 池内 %d 占位剩余 %d' % (
    con.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
    con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0],
    con.execute("SELECT COUNT(*) FROM questions WHERE stem LIKE '（题干缺失%'").fetchone()[0]))
print('quality_flags 悬空 qid: %d' % con.execute(
    'SELECT COUNT(*) FROM quality_flags WHERE qid>0 AND qid NOT IN (SELECT id FROM questions)').fetchone()[0])
print('GET /library ->', c.get('/library?subject=数学').status_code)

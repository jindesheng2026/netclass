# -*- coding: utf-8 -*-
import inspect, sqlite3, sys, os
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import app

print('render_q 签名:', inspect.signature(app.render_q))
print('pick_questions 签名:', inspect.signature(app.pick_questions))

c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
flask_app = getattr(app, 'app', None)
ctx = flask_app.test_request_context('/') if flask_app else None
if ctx:
    ctx.push()
for seq in (2, 4, 22):
    q = c.execute("select * from questions where resource_id=1112 and seq=?", (seq,)).fetchone()
    try:
        html = app.render_q(q['stem'], 1112)
    except TypeError:
        html = app.render_q(q['stem'], 1112, True)
    print('\n--- seq%d 渲染 %d 字节 ---' % (seq, len(html)))
    print('  IMG 引用:', html.count('<img'), '| FFFD:', html.count('\ufffd'))
    print('  片段:', ' '.join(html.split())[:260])
c.close()

print('\n=== 真实组卷（九年级数学，22 题，strict）===')
try:
    res = app.pick_questions(1, '九年级', '数学', '', 22)
    print('返回题数:', len(res))
    ids = [r['id'] if isinstance(r, dict) or hasattr(r, 'keys') else r for r in res]
    print('样例 ids:', ids[:5])
except Exception as e:
    print('组卷调用异常:', type(e).__name__, e)

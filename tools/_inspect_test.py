# -*- coding: utf-8 -*-
"""逐题对照检查台账上线自检：三页 200、打标能落、保存能落、规则能登记（并回滚）"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
os.environ['FLASK_ENV'] = 'production'
import app as A
from flask.sessions import SecureCookieSessionInterface
from playwright.sync_api import sync_playwright

DB = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
qid = c.execute('SELECT id FROM questions WHERE resource_id=19098 ORDER BY seq LIMIT 1').fetchone()['id']
old_ans = c.execute('SELECT answer FROM questions WHERE id=?', (qid,)).fetchone()['answer']
print('测试题 #%d 原答案=%r' % (qid, old_ans))

cookie = SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})
name = A.app.config.get('SESSION_COOKIE_NAME', 'session')
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1500, 'height': 1150})
    ctx.add_cookies([{'name': name, 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()

    for url, shot in [('http://127.0.0.1:8000/qc', 'd25_qc_with_entry.png'),
                      ('http://127.0.0.1:8000/qc/inspect', 'd25_inspect_pick.png'),
                      ('http://127.0.0.1:8000/qc/inspect?rid=19098', 'd25_inspect卷.png'),
                      ('http://127.0.0.1:8000/qc/inspect/rules', 'd25_inspect_rules.png')]:
        r = pg.goto(url, wait_until='load', timeout=60000)
        pg.wait_for_timeout(800)
        print('%s -> %s' % (url.replace('http://127.0.0.1:8000', ''), r.status))
        pg.screenshot(path=os.path.join(ROOT, 'data', 'export', shot))

    # 只记问题
    r = pg.request.post('http://127.0.0.1:8000/qc/inspect/save',
                        form={'qid': str(qid), 'act': 'tag', 'tag': 'ans_wrong',
                              'note': '自检用', 'has_opts': '1', 'next': '/qc/inspect?rid=19098'})
    print('打标 POST ->', r.status)
    # 保存（改答案再改回来，验证备份/回写链路）
    r = pg.request.post('http://127.0.0.1:8000/qc/inspect/save',
                        form={'qid': str(qid), 'act': 'save', 'answer': (old_ans or '') + '_selftest',
                              'has_opts': '1', 'next': '/qc/inspect?rid=19098'})
    print('保存 POST ->', r.status)
    b.close()

row = c.execute('SELECT answer FROM questions WHERE id=?', (qid,)).fetchone()
tags = [x['tag'] for x in c.execute('SELECT tag FROM q_issue_tags WHERE qid=?', (qid,))]
bak = c.execute("SELECT count(*) n FROM _review_bak WHERE qid=? AND code='MANUAL'", (qid,)).fetchone()['n']
log = c.execute("SELECT action,detail FROM q_review_log WHERE qid=? AND code='MANUAL' ORDER BY id", (qid,)).fetchall()
print('保存后答案=%r 标签=%s 备份条=%d' % (row['answer'], tags, bak))
for x in log:
    print('   log %s %s' % (x['action'], (x['detail'] or '')[:70]))

# 回滚
c.execute('UPDATE questions SET answer=? WHERE id=?', (old_ans, qid))
c.execute('DELETE FROM q_issue_tags WHERE qid=?', (qid,))
c.execute("DELETE FROM _review_bak WHERE qid=? AND code='MANUAL'", (qid,))
c.execute("DELETE FROM q_review_log WHERE qid=? AND code='MANUAL'", (qid,))
c.commit()
print('回滚后答案=%r 标签=%s' % (
    c.execute('SELECT answer FROM questions WHERE id=?', (qid,)).fetchone()['answer'],
    [x['tag'] for x in c.execute('SELECT tag FROM q_issue_tags WHERE qid=?', (qid,))]))

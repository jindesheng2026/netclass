# -*- coding: utf-8 -*-
"""用 Flask test_client 注入老师会话，验证「待复核 → 报错 → 目录」全链路（不依赖登录密码）"""
import os, sqlite3, sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app as A

c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
tid = c.execute("SELECT id FROM users WHERE role='teacher' ORDER BY id LIMIT 1").fetchone()[0]
qid = c.execute("SELECT qid FROM quality_flags WHERE active=1 AND flag IN "
                "('stem_next_q','relic_stem','img_missing','empty_stem') LIMIT 1").fetchone()[0]
rid = c.execute("SELECT resource_id FROM questions WHERE id=?", (qid,)).fetchone()[0]
print('老师 uid=%d，样例可疑题 #%d（卷 %d）' % (tid, qid, rid))

cl = A.app.test_client()
with cl.session_transaction() as s:
    s['uid'] = tid

r = cl.get('/q/%d' % qid)
html = r.data.decode('utf-8', 'ignore')
print('单题页 %d｜含灰标：%s｜带题号：%s' % (r.status_code, 'rq-tag' in html,
                                    ('data-qid="%d"' % qid) in html))

r = cl.post('/api/qreport', data={'qid': qid, 'kind': 'stem', 'note': '自动化验证：题干有截断'})
print('报错接口 %d｜%s' % (r.status_code, r.data.decode('utf-8')))

r = cl.get('/qc')
html = r.data.decode('utf-8', 'ignore')
print('/qc %d｜含报错目录：%s｜目录里能查到本题：%s' % (r.status_code, '报错目录' in html,
                                            ('/#%d' % qid) in html or ('#%d' % qid) in html))

n, mx = c.execute('SELECT COUNT(*), MAX(id) FROM q_report').fetchone()
print('q_report 现有 %d 条，最大 id=%s' % (n, mx))
c.execute("DELETE FROM q_report WHERE note LIKE '自动化验证%'")
c.commit()
print('清理验证记录后剩 %d 条' % c.execute('SELECT COUNT(*) FROM q_report').fetchone()[0])
c.close()

# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import app as A

A.app.jinja_env.get_template('qc_flags.html')
A.app.jinja_env.get_template('qc.html')
print('模板编译 ok')

eps = {r.rule for r in A.app.url_map.iter_rules()}
for u in ('/qc', '/qc/flag/<flag>', '/qc/review/crop/<int:rid>/<int:qid>.png'):
    print('route', u, u in eps)

with A.app.test_request_context('/qc/flag/formula_lost_hint'):
    from flask import url_for
    print('url_for flag:', url_for('qc_flag_list', flag='formula_lost_hint'))
    print('url_for crop:', url_for('qc_review_crop', rid=1, qid=2))
    print('url_for q_view:', url_for('q_view', qid=2))

# 用 test client 直接渲染（绕过登录：临时改 teacher_required 不可行，改为直接调用视图函数体）
with A.app.test_request_context('/qc/flag/formula_lost_hint?start=0'):
    from flask import render_template
    import sqlite3
    conn = A.db
    rows = conn.qall("""SELECT f.qid,f.rid,f.sev,f.detail,f.source,f.detected_at,
                               q.seq,q.stem,q.options,q.pickable,r.name rname,r.subject,r.grade
                        FROM quality_flags f JOIN questions q ON q.id=f.qid
                        LEFT JOIN resources r ON r.id=f.rid
                        WHERE f.flag='formula_lost_hint' AND f.active=1
                        ORDER BY (CASE WHEN q.pickable=1 THEN 0 ELSE 1 END), f.qid LIMIT 30""")
    import re
    for r in rows:
        s = re.sub('【IMG:[^】]*】', '[图]', r['stem'] or '')
        r['brief'] = re.sub('\\s+', ' ', s).strip()[:110]
    html = render_template('qc_flags.html', u=None, navon='qc', flag='formula_lost_hint',
                           cn=A.QC_NAMES.get('formula_lost_hint'), rows=rows, tot=2496,
                           start=0, per=30, has_more=True)
    print('渲染 ok, 长度', len(html), '含标题', '疑似符号丢失' in html, '含裁块链', '/qc/review/crop/' in html)

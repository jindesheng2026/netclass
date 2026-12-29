# -*- coding: utf-8 -*-
"""验证第 1 层：parse_resource 是否算出 _cov、msg 是否带「原卷对照」摘要（不写库）"""
import sqlite3
import sys

sys.path.insert(0, r'E:\jin\netclass')
import db
import parser as P

con = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=120)
con.row_factory = sqlite3.Row

for rid in (738840, 738838, 738837):
    r = con.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    rd = dict(r)
    # parse_resource 期望 dict 带 .get
    status, qs, msg, quality = P.parse_resource(rd)
    print('=' * 60)
    print('卷%d %s → %s' % (rid, (rd.get('name') or '')[:36], status))
    print('msg: %s' % msg)
    for q in qs[:6]:
        print('  seq=%s 卷面=%s cov=%.2f  %s' % (q.get('seq'), q.get('_paper_no'), q.get('_cov') or 0,
                                              (q.get('stem') or '').replace('\n', ' ')[:36]))
con.close()

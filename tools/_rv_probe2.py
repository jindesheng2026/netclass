# -*- coding: utf-8 -*-
"""为什么页图是 0：逐题打印 rid、原卷路径、存在性、pages_of、render_page 结果。"""
import os, sys
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import db, review_kit, review_fixers

for code in ('R02', 'R04', 'R06', 'R07'):
    reg = db.q1('SELECT judge_sql FROM issue_registry WHERE code=?', (code,))
    sql = reg['judge_sql']
    base = sql.replace('SELECT id,resource_id,stem,answer,analysis FROM questions',
                       'SELECT id,resource_id,seq,stem,options,answer,analysis,qtype,pickable,images FROM questions')
    rows = db.qall(base + ' AND pickable=1 ORDER BY id LIMIT 4', ())
    print('==', code, 'inpool rows', len(rows))
    for q in rows:
        d = dict(q)
        p = review_kit._source_path(d['resource_id'])
        ex = os.path.exists(p) if p else False
        pages = review_kit.pages_of(d)
        fn = review_kit.render_page(d['resource_id'], pages[0]) if pages else None
        print(' ', d['id'], 'rid', d['resource_id'], 'exists', ex, 'ext', (os.path.splitext(p)[1] if p else ''),
              'pages', pages, 'fn', fn, '| imgs', (d.get('images') or '')[:60])
        print('    cand:', review_fixers.build(code, d).get('note'))

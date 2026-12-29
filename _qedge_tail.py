# -*- coding: utf-8 -*-
"""看断块后每题尾部是否悬空（半句结尾），以及题数差异。"""
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import db, parser

for rid in [int(x) for x in sys.argv[1].split(',')]:
    with db.db() as c:
        r = dict(c.execute('select id,path,name,subject from resources where id=?', [rid]).fetchone())
    os.environ['PARSE_QEDGE'] = '1'
    qs = parser.parse_resource(r)[1]
    print('\n=== rid=%s %s 新题数=%d' % (rid, (r['name'] or '')[:30], len(qs)))
    for q in qs:
        s = (q.get('stem') or '').strip()
        print('  seq=%-4s len=%-4d 尾: %s' % (q.get('seq'), len(s), s.replace('\n', ' ')[-45:]))

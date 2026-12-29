# -*- coding: utf-8 -*-
"""目视抽检：68 卷里挑几卷，打印 gate 判为 clean 的新题，看是否真完整。"""
import sys, os, csv
sys.path.insert(0, r'E:\jin\netclass')
import db, parser, qa

os.environ['PARSE_QEDGE'] = '1'; os.environ['PARSE_SECT'] = '1'
RIDS = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '46218,738301,731640').split(',')]
K = int(sys.argv[2]) if len(sys.argv) > 2 else 6

for rid in RIDS:
    with db.db() as c:
        r = dict(c.execute('select id,path,name,subject,grade,stage from resources where id=?', [rid]).fetchone())
        old = c.execute('select count(*) from questions where resource_id=?', [rid]).fetchone()[0]
    qs = parser.parse_resource(r)[1]
    clean = []
    for q in qs:
        f = qa.check_q(q)
        if not any(s == 1 for _a, s, _b in f):
            clean.append(q)
    print('\n=== rid=%s %s 库内%d题 → 新切%d（clean %d）' % (rid, (r.get('name') or '')[:30], old, len(qs), len(clean)))
    for q in clean[:K]:
        s = (q.get('stem') or '').replace('\n', ' ⏎ ')
        o = q.get('options')
        print('  [%s] %s' % (q.get('qtype'), s[:150]))
        if o:
            print('        选项: %s' % (str(o)[:90]))
        print('        答案: %s' % (str(q.get('answer'))[:40]))

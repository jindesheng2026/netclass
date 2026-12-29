# -*- coding: utf-8 -*-
"""误杀回归：对若干「判断题大户」卷跑守卫，统计清空条数并打印前 5 条"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser
import ans_guard

rids = [int(x) for x in sys.argv[1:]]
tot = 0
for rid in rids:
    r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
    os.makedirs(parser.MEDIA_DIR, exist_ok=True)
    st, qs, msg, q = parser.parse_resource(r)
    n, det = ans_guard.apply(qs)
    nj = sum(1 for x in qs if x.get('qtype') == 'judge')
    na = sum(1 for x in qs if x.get('answer'))
    print('卷%-7d 题%3d 判断%3d 有答案%3d 清空%2d %s' % (rid, len(qs), nj, na, n, (r['name'] or '')[:34]))
    for d in det[:5]:
        print('      _num=%-4s 原=%-14s %s' % (d[0], repr(d[1])[:14], d[2]))
    tot += n
print('合计清空 %d 条' % tot)

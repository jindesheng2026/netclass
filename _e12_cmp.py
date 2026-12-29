# -*- coding: utf-8 -*-
"""改板块归属后，答案数对比：库内 vs 现在解析（顺带看是否误伤正常卷）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser

rids = [int(x) for x in sys.argv[1:]]
print('%-8s %-6s %-6s %-6s %s' % ('卷', '库题', '库存答案', '新题', '新答案'))
tot_o = tot_n = 0
for rid in rids:
    with _db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        oq = c.execute('SELECT count(*) FROM questions WHERE resource_id=? AND pickable=1', (rid,)).fetchone()[0]
        oa = c.execute('SELECT count(*) FROM questions WHERE resource_id=? AND has_answer=1', (rid,)).fetchone()[0]
    r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
    os.makedirs(parser.MEDIA_DIR, exist_ok=True)
    st, qs, msg, q = parser.parse_resource(r)
    na = sum(1 for x in qs if x.get('answer'))
    tot_o += oa
    tot_n += na
    print('%-8d %-6d %-6d %-6d %-5d  %s' % (rid, oq, oa, len(qs), na, (r['name'] or '')[:26]))
print('合计答案：库 %d → 新 %d（差 %+d）' % (tot_o, tot_n, tot_n - tot_o))

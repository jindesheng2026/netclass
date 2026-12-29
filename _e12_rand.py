# -*- coding: utf-8 -*-
"""随机抽样：老库答案数 vs 现在解析的答案数，找「新解析明显少」的卷（D406 严格化回归扫描）"""
import os, sys, random, sqlite3, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser

N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261215

rows = []
with _db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute(
        "select r.id, count(q.id) nq, sum(q.has_answer) na "
        "from resources r join questions q on q.resource_id=r.id "
        "where r.path is not null group by r.id having na>0 and nq>=5"
    ).fetchall()
random.seed(SEED)
sample = random.sample(rows, min(N, len(rows)))
print('库内候选 %d 卷，抽 %d' % (len(rows), len(sample)))
print('%-8s %5s %5s %5s %5s  %s' % ('rid', '库题', '库答', '新题', '新答', '差'))
bad = []
lost_tot = 0
for rid, nq, na in sample:
    r = _db.q1('select * from resources where id=?', (rid,))
    if not r or not r['path'] or not os.path.exists(r['path']):
        print('%-8d 源文件不存在，跳过' % rid)
        continue
    parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
    os.makedirs(parser.MEDIA_DIR, exist_ok=True)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            st, qs, msg, qq = parser.parse_resource(r)
    except Exception as e:
        print('%-8d 解析异常 %s: %s' % (rid, type(e).__name__, e))
        continue
    qs = qs or []
    nn = sum(1 for x in qs if x.get('answer'))
    d = nn - (na or 0)
    flag = ''
    if (na or 0) >= 5 and d <= -3:
        flag = '  <== 少答'
        bad.append((rid, nq, na, len(qs), nn, (r['name'] or '')[:30]))
        lost_tot += -d
    print('%-8d %5d %5d %5d %5d  %+d%s   %s' % (rid, nq, na, len(qs), nn, d, flag, (r['name'] or '')[:24]))
print('\n少答>=3 的卷：%d（合计少 %d 条）' % (len(bad), lost_tot))
for b in bad:
    print(b)

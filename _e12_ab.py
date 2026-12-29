# -*- coding: utf-8 -*-
"""A/B：同一批卷，D406 开/关 各解析一遍，列出「开了反而少」的卷"""
import os, sys, random, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser

N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261215

with _db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute(
        "select r.id, count(q.id) nq, sum(q.has_answer) na "
        "from resources r join questions q on q.resource_id=r.id "
        "where r.path is not null group by r.id having na>0 and nq>=5"
    ).fetchall()
random.seed(SEED)
sample = random.sample(rows, min(N, len(rows)))


def run(rid, on):
    parser._D406 = on
    r = _db.q1('select * from resources where id=?', (rid,))
    parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
    os.makedirs(parser.MEDIA_DIR, exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()):
        st, qs, msg, qq = parser.parse_resource(r)
    return qs or []


print('%-8s %5s %5s %5s %5s %6s %s' % ('rid', '库答', 'ON', 'OFF', 'ON-OFF', '库-ON', '名'))
tot_on = tot_off = 0
worse = []
for rid, nq, na in sample:
    a = run(rid, True)
    b = run(rid, False)
    on = sum(1 for x in a if x.get('answer'))
    off = sum(1 for x in b if x.get('answer'))
    tot_on += on
    tot_off += off
    nm = (_db.q1('select name from resources where id=?', (rid,)) or {}).get('name') or ''
    mark = ''
    if on < off:
        mark = '  <== 开反而少'
        worse.append((rid, na, on, off, nm[:30]))
    print('%-8d %5d %5d %5d %6d %6d%s  %s' % (rid, na or 0, on, off, on - off, (na or 0) - on, mark, nm[:24]))
print('\n合计：ON %d / OFF %d（差 %+d）' % (tot_on, tot_off, tot_on - tot_off))
print('开反而少的卷：%d' % len(worse))
for w in worse:
    print(w)

# -*- coding: utf-8 -*-
"""题干页脚行剥离：用 stemjunk 的同一套判据扫全库，dry 出 CSV，apply 备份写库。"""
import sys, csv, time, collections
sys.path.insert(0, r'E:\jin\netclass')
import db, stemjunk

APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
BAK = sys.argv[2] if len(sys.argv) > 2 else '_stem_junk_bak3'
OUT = r'E:\jin\netclass\data\export\题干小节标题_增量%s_20261213.csv' % ('_bak3' if BAK == '_stem_junk_bak3' else '_' + BAK.strip('_'))
def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

t0 = time.time()
tot = 0
rows = []
rids = set()
kind = collections.Counter()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur = c.execute('select id,resource_id,seq,pickable,stem from questions')
    while True:
        b = cur.fetchmany(2000)
        if not b:
            break
        for q in b:
            tot += 1
            s = q[4] or ''
            nk, dl = stemjunk.scan(s)
            if not dl:
                continue
            for x in dl:
                kind[stemjunk.junk_line(x) or '?'] += 1
            rids.add(q[1])
            rows.append((q[1], q[0], q[2], q[3], len(dl), clean(s), clean(nk), clean('\n'.join(dl))))

print('总', tot, '目标', len(rows), '约%.2f%%' % (len(rows) * 100.0 / tot), '涉卷', len(rids), '%.0fs' % (time.time() - t0))
print('判据', kind.most_common())

p = OUT
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'qid', 'seq', 'pickable', '删行数', '旧题干', '新题干', '被删行'])
    w.writerows(rows)
print('->', p)

if APPLY:
    import datetime
    ts = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=300000')
        c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER, rid INTEGER, stem TEXT, ts TEXT)' % BAK)
        c.execute('DELETE FROM %s' % BAK)
        for r in rows:
            c.execute('insert into %s(qid,rid,stem,ts) values(?,?,?,?)' % BAK, (r[1], r[0], r[5], ts))
        c.commit()
        n = 0
        for r in rows:
            cur = c.execute('update questions set stem=? where id=? and stem=?', (r[6], r[1], r[5]))
            n += cur.rowcount
            if n % 2000 == 0:
                c.commit()
        c.commit()
        bad = sum(1 for r in rows if (c.execute('select stem from questions where id=?', (r[1],)).fetchone()[0] or '').strip() != r[6].strip())
        print('备份', c.execute('select count(*) from %s' % BAK).fetchone()[0], '更新', n, '不一致', bad,
              'pickable', c.execute('select count(*) from questions where pickable=1').fetchone()[0])

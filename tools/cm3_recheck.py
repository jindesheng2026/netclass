# -*- coding: utf-8 -*-
"""用 origcheck2（认「例1/变式1-1/练2」非阿拉伯题号）复核 cm3 补题时被判 fail/few_bad 的卷
只读，不改库。输出 CSV 便于逐卷核对。
"""
import csv
import io
import multiprocessing as mp
import os
import re
import sqlite3
import sys
import time

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
LOG = os.path.join(ROOT, 'data', 'export', 'cm3p_all_apply.log')
OUT = os.path.join(ROOT, 'data', 'export', 'cm3_原卷复核_%s.csv' % time.strftime('%Y%m%d'))
PAT = re.compile(u'\\[orig\\] 卷(\\d+) (few_bad|fail)（')


def collect():
    seen = {}
    with io.open(LOG, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = PAT.search(line)
            if m:
                seen[int(m.group(1))] = m.group(2)
    return seen


def work(rid):
    try:
        import origcheck2 as o2
        con = sqlite3.connect('file:%s?mode=ro' % o2.DB, uri=True)
        con.row_factory = sqlite3.Row
        r = o2.check_rid(con, rid)
        con.close()
        if not r:
            return (rid, '', 0, 0, '', '', 0, 0)
        bs = sum(1 for _s, _n, c in r['pairs'] if c < o2.MINCOV)
        bl = sum(1 for _s, _n, c in r['pairs_loose'] if c < o2.MINCOV)
        return (rid, (r.get('name') or '')[:60], r.get('nq', 0), r.get('blocks', 0),
                r['verdict'], r['verdict_loose'], bs, bl)
    except Exception as e:
        return (rid, 'ERR:' + str(e)[:40], 0, 0, 'err', 'err', 0, 0)


if __name__ == '__main__':
    old = collect()
    rids = sorted(old)
    print(u'日志里被判 fail/few_bad 的卷 %d 份，开始复核…' % len(rids), flush=True)
    t0 = time.time()
    rows = []
    with mp.Pool(8) as pool:
        for k, row in enumerate(pool.imap_unordered(work, rids), 1):
            rows.append(row)
            if k % 100 == 0:
                print(u'  %d/%d  %.0fs' % (k, len(rids), time.time() - t0), flush=True)
    rows.sort(key=lambda r: (r[5] != 'fail', r[0]))
    with io.open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['resource_id', '卷名', '题数', '卷面块数', '旧判定', '新判定strict', '新判定loose',
                    '对不上strict', '对不上loose'])
        for r in rows:
            w.writerow([r[0], r[1], r[2], r[3], old.get(r[0], ''), r[4], r[5], r[6], r[7]])
    from collections import Counter
    cs, cl = Counter(r[4] for r in rows), Counter(r[5] for r in rows)
    print(u'\n旧判定: fail %d / few_bad %d' % (sum(1 for v in old.values() if v == 'fail'),
                                            sum(1 for v in old.values() if v == 'few_bad')))
    print(u'新 strict: %s' % dict(cs))
    print(u'新 loose : %s' % dict(cl))
    print(u'CSV: %s  用时 %.0f 分' % (OUT, (time.time() - t0) / 60))
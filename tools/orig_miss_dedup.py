# -*- coding: utf-8 -*-
"""orig_miss_dedup.py —— orig_unverified 剩余 miss 里的「重复解析」题改判 dup_in_bank

动机：重判后剩下的 miss 里，有一批同卷内题干完全相同（同一份卷被解析多次，
题重复入库）。它们「对不上原卷」不是对照问题，而是重复题，应该走 dup_in_bank。

  python tools/orig_miss_dedup.py --csv data/export/orig_recheck2_XXXX.csv
  python tools/orig_miss_dedup.py --csv ... --apply
"""
import argparse, csv, os, re, sqlite3, datetime
from collections import Counter

DB = r'E:\jin\netclass\data\app.db'


def norm(s):
    return re.sub(r'【[^】]*】', '', s or '').replace('\n', '').replace(' ', '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', required=True)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()

    rows = [r for r in csv.DictReader(open(a.csv, encoding='utf-8-sig')) if r['判定'] == 'miss']
    con = sqlite3.connect(DB, timeout=300)
    con.execute('PRAGMA busy_timeout=300000')
    con.row_factory = sqlite3.Row
    now = datetime.datetime.now().isoformat(timespec='seconds')

    byvol = {}
    for r in rows:
        byvol.setdefault(int(r['卷id']), []).append(r)

    plan = []
    for rid, items in byvol.items():
        cnt = Counter()
        for x in con.execute("SELECT id,stem FROM questions WHERE resource_id=?", (rid,)):
            k = norm(x['stem'])
            if k:
                cnt[k] += 1
        for r in items:
            s = con.execute("SELECT stem FROM questions WHERE id=?", (r['题id'],)).fetchone()['stem']
            k = norm(s)
            if k and cnt[k] > 1:
                plan.append((int(r['题id']), rid, k[:40], cnt[k]))

    print('miss %d 条，其中同卷重复题干 %d 条（涉及卷 %d）' % (len(rows), len(plan), len(byvol)))
    for p in plan[:6]:
        print('  #%s 卷%s 重复%s次 %s' % p)
    if not a.apply:
        print('（dry run）')
        return

    n = 0
    for qid, rid, head, c in plan:
        con.execute("""UPDATE quality_flags SET active=0,
                       detail=COALESCE(detail,'')||' | recheck2:dup('||?||'次)'
                       WHERE qid=? AND flag='orig_unverified'""", (c, qid))
        con.execute("""INSERT INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                       VALUES (?,?,?,?,?,?,?,1)
                       ON CONFLICT(qid,flag) DO UPDATE SET active=1, sev=1, detail=excluded.detail,
                         detected_at=excluded.detected_at, source=excluded.source""",
                    (qid, rid, 'dup_in_bank', 1,
                     '同卷题干重复 %d 次（重复解析）' % c, now, 'recheck2'))
        con.execute("INSERT INTO q_review_log (qid,rid,code,action,detail,at) VALUES (?,?,?,?,?,?)",
                    (qid, rid, 'ORIGCHK', 'mark_dup', '重复%d次' % c, now))
        n += 1
    con.commit()
    left = con.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='orig_unverified' AND active=1").fetchone()[0]
    print('已转 dup_in_bank %d 条；orig_unverified 剩 %d' % (n, left))
    con.close()


if __name__ == '__main__':
    main()
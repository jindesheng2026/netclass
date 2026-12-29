# -*- coding: utf-8 -*-
"""公式符号在位判据：存量抽样 / 全量扫描
用法：
    python _symgate_scan.py --n 300            # 抽样 300 卷 dry
    python _symgate_scan.py --n 5000 --apply   # 扫 5000 卷并落库（flag formula_lost, pickable=0）
"""
import os
import sys
import csv
import time
import random
import sqlite3

BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import formula_gate as fg

DB = os.path.join(BASE, "data", "app.db")
OUT = os.path.join(BASE, "data", "export", "公式符号在位_命中台账_20261212.csv")


def main():
    n = 300
    apply = '--apply' in sys.argv
    for i, a in enumerate(sys.argv):
        if a == '--n':
            n = int(sys.argv[i + 1])
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=300000')
    rids = [r[0] for r in conn.execute(
        "select id from resources where subject='数学' and parse_status='parsed' "
        "and question_count>0").fetchall()]
    random.seed(11)
    sample = random.sample(rids, min(n, len(rids)))
    rows, tot_cand, tot_hit, t0 = [], 0, 0, time.time()
    for k, rid in enumerate(sample):
        qs = [dict(seq=r[0], stem=r[1], images=r[2], options=r[3], answer=r[4], id=r[5])
              for r in conn.execute(
                  'select seq,stem,images,options,answer,id from questions '
                  'where resource_id=? order by seq', (rid,)).fetchall()]
        cand = [q for q in qs if fg._cand(q)]
        tot_cand += len(cand)
        h = fg.apply(conn, rid, qs, [q['id'] for q in qs], dry=True)
        if h:
            tot_hit += len(h)
            if apply:
                fg.apply(conn, rid, qs, [q['id'] for q in qs],
                         flag='formula_lost_hint', source='symgate')
            for qid, det in h:
                rows.append([rid, qid, det])
        if (k + 1) % 50 == 0:
            print('  %d/%d 卷, 候选 %d 命中 %d, %.0fs' % (k + 1, len(sample), tot_cand, tot_hit, time.time() - t0), flush=True)
    if apply:
        conn.commit()
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['rid', 'qid', '说明'])
        w.writerows(rows)
    print('扫 %d 卷：候选题 %d，命中 %d（%.2f%% 候选），%s' % (
        len(sample), tot_cand, tot_hit,
        100.0 * tot_hit / tot_cand if tot_cand else 0,
        '已落库' if apply else 'dry 未落库'))
    print('->', OUT)


if __name__ == '__main__':
    main()

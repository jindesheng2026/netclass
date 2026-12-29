# -*- coding: utf-8 -*-
"""orig_rescan.py —— 用新判据（origmatch）重扫历史「原卷对不上」的卷

数据来源：resources.parse_msg 里带「原卷对照：N/M 题对不上」的卷（parser 当年用旧
「汉字集合覆盖率」判据写的结论），共 2,127 卷。

  python tools/orig_rescan.py                     # dry run，只出对比表
  python tools/orig_rescan.py --apply             # 更新 parse_msg + 题级回池
  python tools/orig_rescan.py --limit 50 --show    # 小范围试跑并打印明细
"""
import argparse, csv, os, re, sqlite3, sys, time, datetime
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import origcheck as oc
import origmatch as om

DB = os.path.join(ROOT, 'data', 'app.db')
OLDRE = re.compile(r'原卷对照：(\d+)/(\d+)\s*题对不上')


def work(args):
    rid, path, subsup = args
    con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
    qs = [dict(zip(('id', 'seq', 'stem'), r)) for r in
          con.execute("SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,))]
    con.close()
    if not qs:
        return rid, ('empty', 0, 0, [])
    try:
        import textkit
        lines, _ = textkit.extract_text_lines(path, None, 'chk', subsup=subsup)
    except Exception as e:
        return rid, ('read_err:%s' % str(e)[:30], 0, len(qs), [])
    blocks = oc.paper_blocks(lines)
    if len(blocks) < 3:
        return rid, ('noblocks', 0, len(qs), [])
    full = om.norm(''.join((l or '') for l in lines))
    verd = {}
    for q in qs:
        v, a, n = om.judge(q, blocks, full)
        verd[q['id']] = (v, a, n, q['seq'])
    proxy = [{'id': q['id'], 'seq': q['seq']} for q in qs]
    for k, t in om.fill_by_neighbor(proxy, verd).items():
        verd[k] = (t[0], t[1], t[2], verd[k][3])
    bad = [q['id'] for q in qs if verd[q['id']][0] != 'ok']
    ok_n = len(qs) - len(bad)
    ratio = ok_n / max(1, len(qs))
    verdict = 'ok' if not bad else ('fail' if ratio < oc.MIN_PAPER_RATIO else 'few_bad')
    return rid, (verdict, len(bad), len(qs), bad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--show', action='store_true')
    ap.add_argument('--workers', type=int, default=14)
    a = ap.parse_args()

    con = sqlite3.connect(DB, timeout=300)
    con.execute('PRAGMA busy_timeout=300000')
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(
        "SELECT id,path,name,subject,ext,parse_msg FROM resources WHERE parse_msg LIKE '%原卷对照%'")]
    old = {}
    for r in rows:
        m = OLDRE.search(r['parse_msg'] or '')
        old[r['id']] = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    if a.limit:
        rows = rows[:a.limit]
    jobs = [(r['id'], r['path'], any(k in (r['subject'] or '') for k in ('化学', '科学', '物理')))
            for r in rows if r['path'] and os.path.exists(r['path'])]
    print('待重扫 %d 卷（无文件 %d）' % (len(jobs), len(rows) - len(jobs)))

    t0 = time.time()
    res = {}
    with Pool(a.workers) as pool:
        for i, (rid, out) in enumerate(pool.imap_unordered(work, jobs), 1):
            res[rid] = out
            if i % 200 == 0:
                print('  %d/%d  %.0fs' % (i, len(jobs), time.time() - t0), flush=True)
    print('耗时 %.0fs' % (time.time() - t0))

    from collections import Counter
    print('新 verdict:', dict(Counter(v[0] for v in res.values())))
    improved = [rid for rid, v in res.items() if v[0] in ('ok', 'few_bad') and old.get(rid, (0, 0))[0] > v[1]]
    print('对不上题数变少的卷:', len(improved))
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    out_csv = os.path.join(ROOT, 'data', 'export', 'orig_rescan_%s.csv' % ts)
    idx = {r['id']: r for r in rows}
    with open(out_csv, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', 'ext', '旧对不上', '旧总题', '新verdict', '新对不上', '新总题', '变化'])
        for rid, v in sorted(res.items(), key=lambda kv: (kv[1][0], -kv[1][1])):
            o = old.get(rid, (0, 0))
            chg = '改善' if o[0] > v[1] else ('持平' if o[0] == v[1] else '变差')
            w.writerow([rid, (idx[rid]['name'] or '')[:60], idx[rid]['ext'], o[0], o[1], v[0], v[1], v[2], chg])
    print('对比表', out_csv)
    if a.show:
        for rid, v in list(res.items())[:10]:
            print('  卷%-7d %-11s 旧 %s/%s → 新 %s/%s' % (rid, v[0], old.get(rid, (0, 0))[0],
                                                    old.get(rid, (0, 0))[1], v[1], v[2]))
    if not a.apply:
        print('（dry run，加 --apply）')
        return

    now = datetime.datetime.now().isoformat(timespec='seconds')
    n_msg = n_pool = n_keep = 0
    for rid, (verdict, nbad, ntot, bad) in res.items():
        if verdict.startswith('read_err') or verdict in ('empty',):
            continue
        if verdict == 'ok':
            newmsg = '原卷对照：全部 %d 题通过' % ntot
        elif verdict == 'noblocks':
            newmsg = '原卷对照：卷面无题号，未判'
        else:
            newmsg = '原卷对照：%d/%d 题对不上' % (nbad, ntot)
        msg = idx[rid]['parse_msg'] or ''
        msg2 = OLDRE.sub(newmsg, msg, count=1)
        if msg2 == msg and newmsg not in msg:
            msg2 = msg + '｜' + newmsg
        con.execute("UPDATE resources SET parse_msg=? WHERE id=?", (msg2, rid))
        n_msg += 1
        for qid in bad:
            # 重扫仍对不上的题：只在它本来就不在池时才补标，池内题不动（只记账）
            pk = con.execute("SELECT pickable FROM questions WHERE id=?", (qid,)).fetchone()
            if pk and pk[0]:
                continue
            con.execute("""INSERT INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                           VALUES (?,?,?,?,?,?,?,1)
                           ON CONFLICT(qid,flag) DO UPDATE SET active=1, sev=1, detail=excluded.detail,
                             detected_at=excluded.detected_at, source=excluded.source""",
                        (qid, rid, 'orig_unverified', 1, 'rescan2：原卷仍对不上（%s）' % verdict, now, 'orig_rescan'))
            n_keep += 1
        if verdict == 'ok':
            ids = [q[0] for q in con.execute("SELECT id FROM questions WHERE resource_id=?", (rid,))]
            if ids:
                ph = ','.join('?' * len(ids))
                flagged = {r[0] for r in con.execute(
                    "SELECT DISTINCT qid FROM quality_flags WHERE flag='orig_unverified' AND qid IN (%s)" % ph, ids)}
                blocked = {r[0] for r in con.execute(
                    """SELECT DISTINCT qid FROM quality_flags WHERE active=1 AND sev=1
                       AND flag<>'orig_unverified' AND qid IN (%s)""" % ph, ids)}
                badset = set(bad)
                for qid in ids:
                    if qid in badset or qid not in flagged:
                        continue
                    con.execute("""UPDATE quality_flags SET active=0
                                   WHERE qid=? AND flag='orig_unverified' AND active=1""", (qid,))
                    if qid in blocked:
                        continue
                    con.execute("UPDATE questions SET pickable=1 WHERE id=? AND pickable=0", (qid,))
                    n_pool += 1
        con.execute("INSERT INTO q_review_log (qid,rid,code,action,detail,at) VALUES (NULL,?,?,?,?,?)",
                    (rid, 'ORIGCHK', 'rescan', '%s 对不上%d/%d' % (verdict, nbad, ntot), now))
    con.commit()
    inpool = con.execute("SELECT SUM(pickable) FROM questions").fetchone()[0]
    left = con.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='orig_unverified' AND active=1").fetchone()[0]
    print('已更新 parse_msg %d 卷；回池 %d 题；orig_unverified 剩 %d；在池 %d'
          % (n_msg, n_pool, left, inpool))
    con.close()


if __name__ == '__main__':
    main()
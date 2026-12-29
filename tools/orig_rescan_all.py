# -*- coding: utf-8 -*-
"""orig_rescan_all.py —— 全库按新判据（origmatch）统一重扫原卷对照

与 orig_rescan.py 的差别：
1) 数据源 = 所有「有题」的资源，不再只看 parse_msg 里带「原卷对照」的 2,127 卷
   （已做过 rescan 的卷跳过，避免重复）
2) 逐批落库 + q_review_log 打点，支持中断后续跑
3) parse_msg 里的「原卷对照：…」段用正则整体替换，保留其它段落

  python tools/orig_rescan_all.py --limit 200 --apply
  python tools/orig_rescan_all.py --apply --workers 14
"""
import argparse, csv, os, re, sqlite3, sys, time, datetime
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import origcheck as oc
import origmatch as om

DB = os.path.join(ROOT, 'data', 'app.db')
SEG = re.compile(r'原卷对照：[^｜]*')


def work(args):
    rid, path, subsup = args
    try:
        con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
        qs = [dict(zip(('id', 'seq', 'stem'), r)) for r in
              con.execute("SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,))]
        con.close()
    except Exception as e:
        return rid, ('dberr:%s' % str(e)[:30], 0, 0, [])
    if not qs:
        return rid, ('empty', 0, 0, [])
    try:
        import textkit
        lines, _ = textkit.extract_text_lines(path, None, 'chk', subsup=subsup)
    except Exception as e:
        return rid, ('read_err:%s' % str(e)[:40], 0, len(qs), [])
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


def apply_batch(con, batch, now, stat):
    """batch: list of (rid, verdict, nbad, ntot, bad)"""
    for rid, verdict, nbad, ntot, bad in batch:
        if verdict.startswith('read_err') or verdict.startswith('dberr') or verdict == 'empty':
            stat['skip'] += 1
            continue
        if verdict == 'ok':
            newmsg = '原卷对照：全部 %d 题通过' % ntot
        elif verdict == 'noblocks':
            newmsg = '原卷对照：卷面无题号，未判'
        else:
            newmsg = '原卷对照：%d/%d 题对不上' % (nbad, ntot)
        row = con.execute("SELECT parse_msg FROM resources WHERE id=?", (rid,)).fetchone()
        msg = (row[0] if row else '') or ''
        if SEG.search(msg):
            msg2 = SEG.sub(newmsg, msg, count=1)
        else:
            msg2 = (msg + '｜' + newmsg) if msg else newmsg
        con.execute("UPDATE resources SET parse_msg=? WHERE id=? AND coalesce(parse_msg,'')<>?",
                    (msg2, rid, msg2))
        stat['msg'] += 1

        # bad 题：只在池外才补标
        if bad:
            for i in range(0, len(bad), 400):
                ch = bad[i:i + 400]
                ph = ','.join('?' * len(ch))
                out = [r[0] for r in con.execute(
                    "SELECT id FROM questions WHERE pickable=0 AND id IN (%s)" % ph, ch)]
                for qid in out:
                    con.execute("""INSERT INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                                   VALUES (?,?,?,?,?,?,?,1)
                                   ON CONFLICT(qid,flag) DO UPDATE SET active=1, sev=1,
                                     detail=excluded.detail, detected_at=excluded.detected_at,
                                     source=excluded.source""",
                                (qid, rid, 'orig_unverified', 1,
                                 'rescan_all：原卷仍对不上（%s）' % verdict, now, 'orig_rescan_all'))
            stat['badq'] += len(bad)

        if verdict == 'ok':
            ids = [r[0] for r in con.execute("SELECT id FROM questions WHERE resource_id=?", (rid,))]
            if ids:
                ph = ','.join('?' * len(ids))
                flagged = {r[0] for r in con.execute(
                    "SELECT DISTINCT qid FROM quality_flags WHERE flag='orig_unverified' AND qid IN (%s)" % ph, ids)}
                blocked = {r[0] for r in con.execute(
                    """SELECT DISTINCT qid FROM quality_flags WHERE active=1 AND sev=1
                       AND flag<>'orig_unverified' AND qid IN (%s)""" % ph, ids)}
                for qid in ids:
                    if qid not in flagged:
                        continue
                    con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='orig_unverified'",
                                (qid,))
                    if qid in blocked:
                        continue
                    cur = con.execute("UPDATE questions SET pickable=1 WHERE id=? AND pickable=0", (qid,))
                    stat['pool'] += cur.rowcount

        con.execute("INSERT INTO q_review_log (qid,rid,code,action,detail,at) VALUES (NULL,?,?,?,?,?)",
                    (rid, 'ORIGCHK', 'rescan_all', '%s 对不上%d/%d' % (verdict, nbad, ntot), now))
        stat['done'] += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--workers', type=int, default=14)
    ap.add_argument('--chunk', type=int, default=400)
    ap.add_argument('--subject', default='')
    ap.add_argument('--redo', action='store_true')
    a = ap.parse_args()

    con = sqlite3.connect(DB, timeout=300)
    con.execute('PRAGMA busy_timeout=300000')
    con.row_factory = sqlite3.Row
    done = {r[0] for r in con.execute(
        "SELECT DISTINCT rid FROM q_review_log WHERE code='ORIGCHK' AND action IN ('rescan','rescan_all')")}
    if a.redo:
        done = set()
    rows = [dict(r) for r in con.execute("""
        SELECT r.id, r.path, r.name, r.ext, r.subject, count(q.id) nq
        FROM resources r JOIN questions q ON q.resource_id=r.id
        WHERE (?='' OR coalesce(r.subject,'') LIKE ?)
        GROUP BY r.id ORDER BY nq ASC, r.id""", (a.subject, '%' + a.subject + '%'))]
    todo = [r for r in rows if r['id'] not in done and r['path'] and os.path.exists(r['path'])]
    print('库里有题资源 %d，已重扫 %d，本次待扫 %d（无文件 %d）'
          % (len(rows), len(rows) - len([r for r in rows if r['id'] not in done]), len(todo),
             len([r for r in rows if r['id'] not in done]) - len(todo)), flush=True)
    if a.limit:
        todo = todo[:a.limit]

    jobs = [(r['id'], r['path'], any(k in (r['subject'] or '') for k in ('化学', '科学', '物理')))
            for r in todo]
    if not a.apply:
        print('（dry run：只跑不写库，%d 卷）' % len(jobs), flush=True)

    stat = dict(done=0, msg=0, pool=0, badq=0, skip=0)
    t0 = time.time()
    buf = []
    with Pool(a.workers) as pool:
        for i, (rid, out) in enumerate(pool.imap_unordered(work, jobs, chunksize=4), 1):
            buf.append((rid,) + out)
            if not a.apply:
                stat['done'] += 1
            if len(buf) >= a.chunk:
                if a.apply:
                    now = datetime.datetime.now().isoformat(timespec='seconds')
                    apply_batch(con, buf, now, stat)
                    con.commit()
                buf = []
                print('  %d/%d  %ds  done=%d pool+%d badq=%d'
                      % (i, len(jobs), time.time() - t0, stat['done'], stat['pool'], stat['badq']), flush=True)
    if buf and a.apply:
        now = datetime.datetime.now().isoformat(timespec='seconds')
        apply_batch(con, buf, now, stat)
        con.commit()

    print('耗时 %.0fs' % (time.time() - t0))
    if a.apply:
        inpool = con.execute("SELECT SUM(pickable) FROM questions").fetchone()[0]
        left = con.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='orig_unverified' AND active=1").fetchone()[0]
        inpool_sev1 = con.execute("""SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid
                                     WHERE f.active=1 AND f.sev=1 AND q.pickable=1""").fetchone()[0]
        print('写 msg %d 卷；回池 %d 题；补标 bad %d 题；orig_unverified 剩 %d（在池 sev1=%d）；在池 %d'
              % (stat['msg'], stat['pool'], stat['badq'], left, inpool_sev1, inpool))
    con.close()


if __name__ == '__main__':
    main()
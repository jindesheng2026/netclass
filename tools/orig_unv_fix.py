# -*- coding: utf-8 -*-
"""orig_unverified 复核重判（全量）

背景：orig_unverified 的 cov 判据在这批卷上失效——13,436 条的 detail 是
「原卷对照覆盖率 0.00（卷面题号 None）」，即对照器没找到题号锚点，不是题错。
抽样 240 条：91.2% 的题干核心汉字串能在原卷全文里直接命中。

判据（按卷提取原卷文本，两侧同样归一化：去【IMG:..】、去「(N分)」、只留汉字）：
  ok     题干汉字 ≥4 且前 16 个汉字在原卷全文命中 → 判为对得上，清 flag 并回池
  loose  前 16 未命中，但 8 字滑窗有 ≥2 个窗口命中 → 记 loose，清 flag 但不自动回池
  miss   都不命中 → 疑似真错位，保留 flag
  notext 题干汉字 <4（纯公式/纯图题）→ 记 note，flag 降为提示（sev=0），不回池
  skip   原卷文本抽取失败 → 不动

用法：python tools/orig_unv_fix.py [--apply] [--workers 12] [--limit N]
"""
import os, re, sys, json, sqlite3, argparse, collections, datetime, time
import multiprocessing as mp

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')
MEDIA = os.path.join(ROOT, 'data', 'media')
HAN = re.compile(u'[\u4e00-\u9fa5]+')


def flat(s):
    s = re.sub(u'【IMG:[^】]*】', ' ', s or '')
    s = re.sub(u'\\(\\s*\\d+\\s*分\\s*\\)', ' ', s)
    return ''.join(HAN.findall(s))


def _work(job):
    rid, path, items = job
    import textkit
    md = os.path.join(MEDIA, str(rid))
    try:
        os.makedirs(md, exist_ok=True)
        lines = textkit.extract_text_lines(path, md, 'rc%d' % rid)[0]
        src = flat(' '.join(x for x in lines if x and x.strip()))
    except Exception as e:
        return rid, 'skip', str(e)[:60], [(qid, 'skip', '') for qid, _ in items]
    out = []
    for qid, stem in items:
        core = flat(stem)
        if len(core) < 4:
            out.append((qid, 'notext', core[:20])); continue
        probe = core[:16]
        if probe in src:
            out.append((qid, 'ok', probe)); continue
        hits = sum(1 for i in range(0, max(1, len(core) - 8), 8) if core[i:i + 8] and core[i:i + 8] in src)
        out.append((qid, 'loose' if hits >= 2 else 'miss', core[:20]))
    return rid, 'ok', '', out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--workers', type=int, default=12)
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()

    conn = sqlite3.connect(DB, timeout=300)
    conn.execute('PRAGMA busy_timeout=300000')
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""SELECT f.qid, f.rid, f.sev, q.stem, q.pickable, r.path
                           FROM quality_flags f JOIN questions q ON q.id=f.qid
                           LEFT JOIN resources r ON r.id=f.rid
                           WHERE f.flag='orig_unverified' AND f.active=1""").fetchall()
    byvol = collections.OrderedDict()
    for r in rows:
        byvol.setdefault(r['rid'], {'path': r['path'], 'items': []})['items'].append((r['qid'], r['stem'] or ''))
    jobs = [(rid, v['path'], v['items']) for rid, v in byvol.items() if v['path']]
    if a.limit:
        jobs = jobs[:a.limit]
    print('待复核 %d 条 / %d 卷；本批 %d 卷' % (len(rows), len(byvol), len(jobs)))

    t0 = time.time()
    stat = collections.Counter()
    verdict = {}
    with mp.Pool(a.workers) as pool:
        for n, (rid, st, msg, out) in enumerate(pool.imap_unordered(_work, jobs, chunksize=4), 1):
            if st == 'skip':
                stat['卷抽取失败'] += 1
            for qid, v, info in out:
                verdict[qid] = (rid, v, info)
                stat[v] += 1
            if n % 200 == 0:
                print('  ..%d/%d 卷 %ds' % (n, len(jobs), int(time.time() - t0)))
    print('判定:', dict(stat), '用时 %ds' % int(time.time() - t0))

    ok_ids = [q for q, (r, v, i) in verdict.items() if v in ('ok', 'loose')]
    print('可清 flag（ok+loose）%d 条；疑似真错位 %d；纯公式/图 %d' % (
        len(ok_ids), stat['miss'], stat['notext']))

    if not a.apply:
        for q, (r, v, i) in list(verdict.items())[:8]:
            print('  %-6s q%-8s 卷%-7s %r' % (v, q, r, i))
        print('（dry run，加 --apply 执行）')
        return

    now = datetime.datetime.now().isoformat(timespec='seconds')
    conn.execute("""CREATE TABLE IF NOT EXISTS _orig_unv_bak
                    (qid INTEGER, rid INTEGER, old_pickable INTEGER, verdict TEXT, note TEXT, at TEXT)""")
    repool = noclear = 0
    for qid, (rid, v, info) in verdict.items():
        if v in ('ok', 'loose'):
            oldp = conn.execute('SELECT pickable FROM questions WHERE id=?', (qid,)).fetchone()['pickable']
            conn.execute("INSERT INTO _orig_unv_bak VALUES (?,?,?,?,?,?)", (qid, rid, oldp, v, info, now))
            conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | orig_ok_substr' "
                         "WHERE qid=? AND flag='orig_unverified'", (qid,))
            # 只有 ok 且没有别的 sev<=1 阻断标记的才回池
            other = conn.execute("""SELECT COUNT(*) n FROM quality_flags
                                    WHERE qid=? AND active=1 AND sev IN (1)""", (qid,)).fetchone()['n']
            if v == 'ok' and oldp == 0 and other == 0:
                conn.execute("UPDATE questions SET pickable=1 WHERE id=?", (qid,))
                repool += 1
            else:
                noclear += 1
            conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                         (qid, 'ORIGREV', 'orig_ok', v + ': ' + info[:40], now))
        elif v == 'notext':
            conn.execute("UPDATE quality_flags SET sev=0, detail=COALESCE(detail,'')||' | 纯公式/图题无法文本校验' "
                         "WHERE qid=? AND flag='orig_unverified'", (qid,))
            conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                         (qid, 'ORIGREV', 'orig_notext', info[:40], now))
    conn.commit()
    left = conn.execute("SELECT COUNT(*) n FROM quality_flags WHERE flag='orig_unverified' AND active=1").fetchone()['n']
    print('已清 %d 条（回池 %d，未回池 %d）；剩 orig_unverified %.0f 条' % (len(ok_ids), repool, noclear, left))
    conn.close()


if __name__ == '__main__':
    main()
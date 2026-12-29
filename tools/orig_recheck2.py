# -*- coding: utf-8 -*-
"""orig_recheck2.py —— 用新判据（origmatch）重判 orig_unverified 全量

默认跑 sev=0/1 两类（sev0=835 纯公式图，sev1=75 疑似错位），也可 --sev 指定。

  python tools/orig_recheck2.py                       # dry run，出判定表
  python tools/orig_recheck2.py --apply               # 落库
  python tools/orig_recheck2.py --sev 1 --apply       # 只处理 sev=1

落库规则：
  ok(seq/num/seq_empty/neighbor) → 清 orig_unverified；若该题无其他 active 的 sev=1
                                   标记则 pickable=1 回池
  tail_leak                     → 转 stem_next_q（sev=2，需截断，不回池）
  miss                          → 保留 orig_unverified，detail 记新判据结果
"""
import argparse, csv, os, re, sqlite3, sys, time, datetime
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import origmatch as om

DB = r'E:\jin\netclass\data\app.db'

# 讲义结构词：题干尾部被解析吞进来的「第X讲 / 考点X / 题型X /（解析版）（学生版）」
LECT = re.compile(r'(?:^|\n)\s*(第\s*\d+\s*讲|考点[一二三四五六七八九十]+|题型[一二三四五六七八九十]+|.{0,30}（(?:解析版|学生版|试卷版)）)')
IMGTAG = re.compile(r'【(?:IMG|FIG)[:：][^】]{0,200}】')


def clean_stem(s):
    """切掉题干里的讲义结构尾巴，但保留其中的图标记。返回 (新题干, 切掉的片段 or None)"""
    m = LECT.search(s or '')
    if not m:
        return s, None
    tail = s[m.start():]
    imgs = IMGTAG.findall(tail)
    head = s[:m.start()].rstrip()
    if len(head) < 8:                # 切完剩不下东西，不动
        return s, None
    return (head + (' ' + ''.join(imgs) if imgs else '')), m.group(1).strip()[:24]


def work(args):
    rid, rows, path, subsup = args
    try:
        blocks, full = om.load_blocks(path, subsup=subsup)
    except Exception as e:
        return rid, [(r['id'], 'read_err', '', str(e)[:60]) for r in rows]
    qs = [{'id': r['id'], 'seq': r['seq'], 'stem': r['stem']} for r in rows]
    verdict = {}
    for q in qs:
        v, a, n = om.judge(q, blocks, full)
        verdict[q['id']] = (v, a, n, q['seq'])
    add = om.fill_by_neighbor(qs, verdict)
    for qid, t in add.items():
        verdict[qid] = (t[0], t[1], t[2], verdict[qid][3])
    return rid, [(q['id'], v[0], v[1], v[2]) for q in qs for v in [verdict[q['id']]]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--sev', type=int, default=-1)
    ap.add_argument('--workers', type=int, default=12)
    a = ap.parse_args()

    ro = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
    ro.row_factory = sqlite3.Row
    sql = """SELECT q.id,q.resource_id rid,q.seq,q.stem,f.sev,f.detail FROM quality_flags f
             JOIN questions q ON q.id=f.qid
             WHERE f.flag='orig_unverified' AND f.active=1"""
    p = []
    if a.sev >= 0:
        sql += " AND f.sev=?"
        p.append(a.sev)
    rows = [dict(r) for r in ro.execute(sql, p)]
    print('待重判', len(rows), '条')

    per = {}
    for r in rows:
        per.setdefault(r['rid'], []).append(r)
    jobs = []
    for rid, items in per.items():
        rr = ro.execute("SELECT path,subject FROM resources WHERE id=?", (rid,)).fetchone()
        if not rr or not rr['path'] or not os.path.exists(rr['path']):
            continue
        subsup = any(k in (rr['subject'] or '') for k in ('化学', '科学', '物理'))
        jobs.append((rid, items, rr['path'], subsup))
    print('可读卷', len(jobs), '（跳过无文件卷 %d）' % (len(per) - len(jobs)))

    t0 = time.time()
    res = {}
    with Pool(a.workers) as pool:
        for i, (rid, items) in enumerate(pool.imap_unordered(work, jobs), 1):
            for it in items:
                res[it[0]] = it[1:]
            if i % 40 == 0:
                print('  已处理 %d/%d 卷  %.0fs' % (i, len(jobs), time.time() - t0), flush=True
                      )
    from collections import Counter
    print('耗时 %.0fs' % (time.time() - t0))
    print('判定:', dict(Counter(v[0] for v in res.values())))
    print('依据:', dict(Counter(v[1] for v in res.values() if v[0] == 'ok')))

    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    out = os.path.join(r'E:\jin\netclass\data\export', 'orig_recheck2_%s.csv' % ts)
    idx = {r['id']: r for r in rows}
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '题序', 'sev', '判定', '依据', '说明', 'stem前80'])
        for qid, (v, anc, note) in sorted(res.items(), key=lambda kv: (idx[kv[0]]['rid'], idx[kv[0]]['seq'] or 0)):
            r = idx[qid]
            w.writerow([qid, r['rid'], r['seq'], r['sev'], v, anc, note, (r['stem'] or '')[:80].replace('\n', ' ')])
    print('明细', out)

    if not a.apply:
        print('（dry run，加 --apply 落库）')
        return

    con = sqlite3.connect(DB, timeout=300)
    con.execute('PRAGMA busy_timeout=300000')
    now = datetime.datetime.now().isoformat(timespec='seconds')
    n_ok = n_leak = n_cut = 0
    blocked = 0
    for qid, (v, anc, note) in res.items():
        rid = idx[qid]['rid']
        if v == 'ok':
            other = con.execute("""SELECT COUNT(*) FROM quality_flags WHERE qid=? AND active=1 AND sev=1
                                   AND flag<>'orig_unverified'""", (qid,)).fetchone()[0]
            # 顺带切掉题干尾部的讲义结构词（第X讲/考点X/（解析版）…）
            st = con.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
            ns, cut = clean_stem(st)
            if cut:
                con.execute("UPDATE questions SET stem=? WHERE id=?", (ns, qid))
                con.execute("""INSERT INTO q_review_log (qid,rid,code,action,detail,at)
                               VALUES (?,?,?,?,?,?)""", (qid, rid, 'ORIGCHK', 'stem_cut_lect', cut, now))
                n_cut += 1
            con.execute("""UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | recheck2:'||?
                           WHERE qid=? AND flag='orig_unverified'""", (anc, qid))
            if other:
                blocked += 1
            else:
                con.execute("UPDATE questions SET pickable=1 WHERE id=? AND pickable=0", (qid,))
            con.execute("INSERT INTO q_review_log (qid,rid,code,action,detail,at) VALUES (?,?,?,?,?,?)",
                        (qid, rid, 'ORIGCHK', 'recheck2_ok', anc + ' ' + note, now))
            n_ok += 1
        elif v == 'tail_leak':
            con.execute("""UPDATE quality_flags SET active=0 WHERE qid=? AND flag='orig_unverified'""", (qid,))
            ex = con.execute("SELECT 1 FROM quality_flags WHERE qid=? AND flag='stem_next_q' AND active=1", (qid,)).fetchone()
            if not ex:
                con.execute("""INSERT INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                               VALUES (?,?,?,?,?,?,?,1)
                               ON CONFLICT(qid,flag) DO UPDATE SET active=1, sev=1, detail=excluded.detail,
                                 detected_at=excluded.detected_at, source=excluded.source""",
                            (qid, rid, 'stem_next_q', 1,
                             'recheck2：题干尾部吞了下一题（%s）' % note, now, 'recheck2'))
            con.execute("INSERT INTO q_review_log (qid,rid,code,action,detail,at) VALUES (?,?,?,?,?,?)",
                        (qid, rid, 'ORIGCHK', 'recheck2_tail_leak', note, now))
            n_leak += 1
        else:
            con.execute("""UPDATE quality_flags SET detail=COALESCE(detail,'')||' | recheck2:miss('||?||')'
                           WHERE qid=? AND flag='orig_unverified'""", (note, qid))
    con.commit()
    inpool = con.execute("SELECT SUM(pickable) FROM questions").fetchone()[0]
    left = con.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='orig_unverified' AND active=1").fetchone()[0]
    print('落库：ok %d（其中被其他 sev=1 标记拦住 %d 未回池）、tail_leak %d、miss %d、切讲义尾巴 %d'
          % (n_ok, blocked, n_leak, len(res) - n_ok - n_leak, n_cut))
    print('orig_unverified 剩 %d；在池 %d' % (left, inpool))
    con.close()


if __name__ == '__main__':
    main()
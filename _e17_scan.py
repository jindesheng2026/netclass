# -*- coding: utf-8 -*-
"""D411 体检（只读）：口径A 卷，逐题回到原卷区间，判「答案是否被前题吞掉」
用法：
  python _e17_scan.py                 # 全量 口径A
  python _e17_scan.py --limit 200
  python _e17_scan.py --rids 738610 743341
  python _e17_scan.py --cached        # 只做判定，不重新抽取
输出：data/export/吞题体检_<ts>.json / .md
"""
import os, sys, re, json, glob, time, sqlite3, argparse, multiprocessing as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textkit
from _e15_truth import norm, head_of, pick_answer

CACHE_DIR = os.path.join('data', 'export', '_e17_lines')
SCRATCH = os.path.join('data', 'media', '_e17scratch')
MAXGAP = 200


def extract_one(job):
    rid, path = job
    fp = os.path.join(CACHE_DIR, '%d.json' % rid)
    if os.path.exists(fp):
        try:
            return rid, json.load(open(fp, encoding='utf-8')), None
        except Exception:
            pass
    if not os.path.exists(path):
        return rid, None, '源文件缺失'
    md = os.path.join('data', 'media', str(rid))
    tmp = None
    if not os.path.isdir(md):
        tmp = os.path.join(SCRATCH, '%s_%d' % (os.getpid(), rid))
        os.makedirs(tmp, exist_ok=True)
        md = tmp
    try:
        lines, _ = textkit.extract_text_lines(path, md, 'p%d' % rid)
    except Exception as e:
        return rid, None, '抽取失败:%s' % e
    finally:
        if tmp:
            import shutil
            try:
                shutil.rmtree(tmp, ignore_errors=True)
            except Exception:
                pass
    try:
        json.dump(lines, open(fp, 'w', encoding='utf-8'), ensure_ascii=False)
    except Exception:
        pass
    return rid, lines, None


def seg_truth(lines, stem, start, end):
    i = start
    if i is None:
        for k, ln in enumerate(lines):
            h = head_of(stem)
            if h and h in norm(ln):
                i = k
                break
    if i is None:
        return None, None
    j = end if (end and end > i) else min(len(lines), i + MAXGAP)
    return pick_answer('\n'.join(lines[i:j])), i


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mincov', type=float, default=0.5)
    ap.add_argument('--minsw', type=int, default=3)
    ap.add_argument('--rids', nargs='*', type=int)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--cached', action='store_true')
    a = ap.parse_args()
    os.makedirs(CACHE_DIR, exist_ok=True)
    os.makedirs(SCRATCH, exist_ok=True)

    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')
    rows = conn.execute(
        'SELECT r.id, r.name, r.path, COUNT(*) tot, '
        'SUM(CASE WHEN q.answer IS NOT NULL AND q.answer<>\'\' THEN 1 ELSE 0 END) hasa, '
        'SUM(CASE WHEN (q.answer IS NULL OR q.answer=\'\') AND LENGTH(q.stem)>300 THEN 1 ELSE 0 END) sw '
        'FROM questions q JOIN resources r ON r.id=q.resource_id GROUP BY r.id').fetchall()
    vols = [r for r in rows if r[2] and r[3] and r[4] * 1.0 / r[3] >= a.mincov and r[5] >= a.minsw]
    if a.rids:
        vols = [r for r in vols if r[0] in set(a.rids)]
    if a.limit:
        vols = sorted(vols, key=lambda r: -r[5])[:a.limit]
    print('口径A 卷数 %d' % len(vols))
    jobs = [(r[0], r[2]) for r in vols]

    lines_of = {}
    failed = []
    if a.cached:
        for rid, path in jobs:
            fp = os.path.join(CACHE_DIR, '%d.json' % rid)
            if os.path.exists(fp):
                lines_of[rid] = json.load(open(fp, encoding='utf-8'))
    else:
        t0 = time.time()
        with mp.Pool(a.workers) as pool:
            for n, (rid, lines, err) in enumerate(pool.imap_unordered(extract_one, jobs, chunksize=4), 1):
                if lines is None:
                    failed.append((rid, err))
                else:
                    lines_of[rid] = lines
                if n % 100 == 0 or n == len(jobs):
                    print('抽取 %d/%d  失败%d  %.1fs' % (n, len(jobs), len(failed), time.time() - t0))
        if failed:
            print('抽取失败 %d 卷：%s' % (len(failed), failed[:8]))

    out = []
    agg = dict(vol=0, q=0, need=0, ans_empty=0, sw=0, swallow=0, noinline=0, fine=0,
               mism=0, cant=0)
    for rid, name, path, tot, hasa, sw in vols:
        lines = lines_of.get(rid)
        if not lines:
            continue
        qs = conn.execute('SELECT id,seq,src_seq,stem,answer,qtype FROM questions '
                          'WHERE resource_id=? ORDER BY seq', (rid,)).fetchall()
        # 先定位全部题目，得到「本题区间终点 = 下一题起点」
        starts = {}
        for qid, seq, src, stem, ans, qt in qs:
            h = head_of(stem)
            if not h:
                continue
            for k, ln in enumerate(lines):
                if h in norm(ln):
                    starts[qid] = k
                    break
        ordered = sorted((l, q) for q, l in starts.items())
        nxt = {}
        for k, (l, qid) in enumerate(ordered):
            nxt[qid] = ordered[k + 1][0] if k + 1 < len(ordered) else None
        items = []
        for qid, seq, src, stem, ans, qt in qs:
            agg['q'] += 1
            empty = not (ans or '').strip()
            long_stem = len(stem or '') > 300
            if not (empty and long_stem):
                # 反向校验：有答案的题，库值是否等于本题区间内的原卷真值
                truth, st = seg_truth(lines, stem, starts.get(qid), nxt.get(qid))
                if truth:
                    agg['fine'] += 1 if norm(ans) == norm(truth) else 0
                    if norm(ans) != norm(truth):
                        agg['mism'] += 1
                        items.append(dict(qid=qid, seq=src, kind='库答案≠原卷区间', stem=(stem or '')[:60],
                                          lib=(ans or '')[:60], truth=truth[:60]))
                else:
                    agg['cant'] += 1
                continue
            agg['sw'] += 1
            truth, st = seg_truth(lines, stem, starts.get(qid), nxt.get(qid))
            if st is None:
                agg['cant'] += 1
                items.append(dict(qid=qid, seq=src, kind='原卷定位不到', stem=(stem or '')[:60]))
                continue
            if truth:
                agg['swallow'] += 1
                items.append(dict(qid=qid, seq=src, kind='原卷有答案·本题空=被吞', stem=(stem or '')[:60],
                                  truth=truth[:80]))
            else:
                agg['noinline'] += 1
        out.append(dict(rid=rid, name=name, path=path, tot=tot, hasa=hasa, sw=sw, items=items))
        if len(out) % 50 == 0:
            print('判定 %d 卷  疑似吞题 %d' % (len(out), agg['swallow']))

    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', '吞题体检_%s.json' % ts)
    json.dump(dict(at=ts, agg=agg, failed=failed, vols=out), open(fp, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    # 小结
    rows2 = sorted(out, key=lambda v: -sum(1 for i in v['items'] if i['kind'].startswith('原卷有答案')))
    md = ['# 吞题体检（D411 只读）%s' % ts, '',
          '- 口径A 卷数：%d（抽取成功 %d，失败 %d）' % (len(vols), len(out), len(failed)),
          '- 题数：%d；其中「无答案且题干>300字」%d 题' % (agg['q'], agg['sw']),
          '- **判定为被吞（原卷有答案·本题空）：%d 题**' % agg['swallow'],
          '- 原卷无内联答案（不是吞题）：%d 题' % agg['noinline'],
          '- 有答案题的区间反向校验：与库一致 %d 题、不一致 %d 题、原卷取不到 %d 题'
          % (agg['fine'], agg['mism'], agg['cant']),
          '- 定位不到：%d 题' % max(0, agg['sw'] - agg['swallow'] - agg['noinline']), '',
          '| 卷 | 题数 | 有答案 | 可疑 | 判吞 | 库≠原卷 |', '|---|---|---|---|---|---|']
    for v in rows2[:25]:
        sw_ = sum(1 for i in v['items'] if i['kind'].startswith('原卷有答案'))
        mm = sum(1 for i in v['items'] if i['kind'] == '库答案≠原卷区间')
        md.append('| %s | %d | %d | %d | %d | %d |' % (v['rid'], v['tot'], v['hasa'], v['sw'], sw_, mm))
    fpm = os.path.join('data', 'export', '吞题体检_%s.md' % ts)
    open(fpm, 'w', encoding='utf-8').write('\n'.join(md))
    print(json.dumps(agg, ensure_ascii=False))
    print('→', fp)
    print('→', fpm)


if __name__ == '__main__':
    main()

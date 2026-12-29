# -*- coding: utf-8 -*-
"""D406 上线后：stale 队列按批预演（4 进程并行，只做沙盒，不落库）

用法：
    python _e13_par.py --limit 100 [--start 0] [--workers 4]

每个 worker 用独立的沙盒库和媒体目录（data/_replay_w<i>），互不干扰。
输出：data/export/replay_batch_<start>_<limit>_<ts>.json / .md
"""
import os, sys, json, time, argparse, multiprocessing as mp, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay, db as _db

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.path.join('data', 'export', 'stale_queue.json')


def work(job):
    idx, ids, names, metas = job
    import replay as R
    base = os.path.join(HERE, 'data', '_replay_w%d' % idx)
    os.makedirs(base, exist_ok=True)
    R.WORK = base
    R.TMPDB = os.path.join(base, 'replay.db')
    R.TMPMEDIA = os.path.join(base, 'media')
    out = []
    for rid, nm, meta in zip(ids, names, metas):
        t1 = time.time()
        rec = {'id': rid, 'name': nm}
        rec.update(meta)
        try:
            ret, log, rows = R.replay(rid)
            m = R.compare(rid, rows)
            v = R.verdict(m)
            rec.update({'box_q': m['box'], 'same': m['same'], 'verdict': v,
                        'lib': m['lib'], 'only_lib': m['only_lib'], 'only_box': m['only_box'],
                        'ans_lost': m['ans_lost'], 'ans_gain': m['ans_gain'],
                        'ans_chg': m['ans_chg'], 'stem_shrink': m['stem_shrink'],
                        'opt_lost': m['opt_lost'], 'steps': R.steps(log),
                        'sec': round(time.time() - t1, 1)})
            print('[w%d] %-8d 库%-4s 盒%-4s 全同%-3s %-4s %.1fs' %
                  (idx, rid, m['lib'], m['box'], m['same'], v, rec['sec']), flush=True)
        except Exception as e:
            rec['error'] = '%s: %s' % (type(e).__name__, e)
            print('[w%d] %-8d 失败 %s' % (idx, rid, rec['error']), flush=True)
        out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=100)
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()

    q = json.load(open(QUEUE, encoding='utf-8'))
    items = q['items'][a.start:a.start + a.limit]
    ts = time.strftime('%Y%m%d_%H%M')
    t0 = time.time()
    k = a.workers
    jobs = []
    for i in range(k):
        sub = items[i::k]
        ids = [x['id'] for x in sub]
        names = [x.get('name') for x in sub]
        metas = [{'stage': x.get('stage'), 'subject': x.get('subject'),
                  'lib_q': x.get('question_count')} for x in sub]
        jobs.append((i, ids, names, metas))
    with mp.Pool(k) as pool:
        res = pool.map(work, jobs)
    recs = [r for part in res for r in part]
    recs.sort(key=lambda x: items.index(next(i for i in items if i['id'] == x['id'])))

    from collections import Counter
    cv = Counter(x.get('verdict') or ('失败' if 'error' in x else '?') for x in recs)
    out = {'engine': q.get('engine'), 'start': a.start, 'limit': len(items),
           'workers': k, 'elapsed': round(time.time() - t0, 1),
           'verdicts': dict(cv), 'items': recs}
    pj = os.path.join('data', 'export', 'replay_batch_%d_%d_%s.json' % (a.start, len(items), ts))
    json.dump(out, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    pm = pj.replace('.json', '.md')
    with open(pm, 'w', encoding='utf-8') as f:
        f.write('# stale 队列第 %d~%d 卷预演（引擎 %s，%d 进程）\n\n' %
                (a.start + 1, a.start + len(items), q.get('engine'), k))
        f.write('耗时 %.1f 秒；结论分布：%s\n\n' % (out['elapsed'], json.dumps(cv, ensure_ascii=False)))
        f.write('| 卷ID | 学段 | 学科 | 库题 | 沙盒题 | 全同 | 结论 | 答案丢/补/变 |\n|---|---|---|---|---|---|---|---|\n')
        for x in recs:
            f.write('| %s | %s | %s | %s | %s | %s | %s | %s/%s/%s |\n' % (
                x['id'], x.get('stage') or '', x.get('subject') or '', x.get('lib_q'),
                x.get('box_q'), x.get('same'), x.get('verdict') or x.get('error'),
                x.get('ans_lost'), x.get('ans_gain'), x.get('ans_chg')))
    print('\n结论分布：%s' % json.dumps(cv, ensure_ascii=False))
    print('耗时 %.1f 秒；明细 %s' % (out['elapsed'], pj))


if __name__ == '__main__':
    main()

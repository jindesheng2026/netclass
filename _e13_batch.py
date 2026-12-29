# -*- coding: utf-8 -*-
"""D406 上线后：stale 队列按批预演（只做沙盒，不落库）

用法：
    python _e13_batch.py --limit 100            # 取队列前 100 卷跑沙盒
    python _e13_batch.py --limit 100 --start 100  # 跳过前 100，跑第二批

输出：
    data/export/replay_batch_<start>_<limit>_<ts>.json  逐卷判定
    data/export/replay_batch_<start>_<limit>_<ts>.md    人看的小结
"""
import os, sys, json, time, argparse, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay, db as _db

QUEUE = os.path.join('data', 'export', 'stale_queue.json')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=100)
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--det', action='store_true', help='顺带跑确定性自测')
    a = ap.parse_args()

    q = json.load(open(QUEUE, encoding='utf-8'))
    items = q['items'][a.start:a.start + a.limit]
    ts = time.strftime('%Y%m%d_%H%M')
    out = {'engine': q.get('engine'), 'built_at': q.get('built_at'),
           'start': a.start, 'limit': len(items), 'started': ts, 'items': []}
    t0 = time.time()
    for i, it in enumerate(items, 1):
        rid = it['id']
        t1 = time.time()
        rec = {'id': rid, 'name': it.get('name'), 'stage': it.get('stage'),
               'subject': it.get('subject'), 'lib_q': it.get('question_count')}
        try:
            ret, log, rows = replay.replay(rid)
            m = replay.compare(rid, rows)
            v = replay.verdict(m)
            rec.update({'box_q': m['box'], 'same': m['same'], 'verdict': v,
                        'lib': m['lib'], 'only_lib': m['only_lib'], 'only_box': m['only_box'],
                        'ans_lost': m['ans_lost'], 'ans_gain': m['ans_gain'],
                        'ans_chg': m['ans_chg'], 'stem_shrink': m['stem_shrink'],
                        'opt_lost': m['opt_lost'], 'steps': replay.steps(log)})
            if a.det:
                rec['det'] = 'same' if replay.det(rid) else 'DIFF'
            print('[%3d/%3d] %-8d %-4s %-6s 库%-4s 盒%-4s 全同%-3s %-4s  %.1fs' %
                  (i, len(items), rid, rec['stage'] or '', rec['subject'] or '',
                   m['lib'], m['box'], m['same'], v, time.time() - t1), flush=True)
        except Exception as e:
            rec['error'] = '%s: %s' % (type(e).__name__, e)
            print('[%3d/%3d] %-8d 失败 %s' % (i, len(items), rid, rec['error']), flush=True)
        out['items'].append(rec)

    # 汇总
    from collections import Counter
    cv = Counter(x.get('verdict') or ('失败' if 'error' in x else '?') for x in out['items'])
    out['verdicts'] = dict(cv)
    out['elapsed'] = round(time.time() - t0, 1)
    pj = os.path.join('data', 'export', 'replay_batch_%d_%d_%s.json' % (a.start, len(items), ts))
    json.dump(out, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    pm = pj.replace('.json', '.md')
    with open(pm, 'w', encoding='utf-8') as f:
        f.write('# stale 队列第 %d~%d 卷预演（引擎 %s）\n\n' %
                (a.start + 1, a.start + len(items), q.get('engine')))
        f.write('耗时 %.1f 秒；结论分布：%s\n\n' % (out['elapsed'], json.dumps(cv, ensure_ascii=False)))
        f.write('| 卷ID | 学段 | 学科 | 库题 | 沙盒题 | 全同 | 结论 | 答案丢/补/变 |\n|---|---|---|---|---|---|---|---|\n')
        for x in out['items']:
            f.write('| %s | %s | %s | %s | %s | %s | %s | %s/%s/%s |\n' % (
                x['id'], x.get('stage') or '', x.get('subject') or '', x.get('lib_q'),
                x.get('box_q'), x.get('same'), x.get('verdict') or x.get('error'),
                x.get('ans_lost'), x.get('ans_gain'), x.get('ans_chg')))
    print('\n结论分布：%s' % json.dumps(cv, ensure_ascii=False))
    print('明细：%s' % pj)


if __name__ == '__main__':
    main()

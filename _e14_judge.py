# -*- coding: utf-8 -*-
"""D408 人工看 29 卷：逐题判定「库里的答案坏 / 沙盒的答案坏 / 两边都像答案但不同」

用法：python _e14_judge.py [--limit N] [--workers 4]
输出：data/export/replay_manualjudge_<ts>.json / .md
"""
import os, sys, json, re, time, argparse, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay, db as _db

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.join('data', 'export', 'replay_batch_0_100_20261215_0857.json')

SYM = re.compile(r'^[\s√×✓✗对错+\-±]+$')
CHOICE = re.compile(r'^[A-DＡ-Ｄ]{1,4}$')
JUDGE = re.compile(r'^(√|×|✓|✗|对|错|正确|错误|T|F)$')


def norm(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()


def junk(q, val, stem):
    """答案值是否明显是垃圾（不是真答案）。分题型判：解答题的长答案不算垃圾。"""
    v = norm(val)
    t = q.get('qtype') or ''
    if not v:
        return '空'
    if '【IMG:' in v and len(re.sub(r'【IMG:[^】]*】', '', v).strip(' ．。')) <= 1:
        return '只有图占位'
    if '故选' in v or '【解答】' in v or '【分析】' in v or '【详解】' in v:
        return '含解析套话'
    s = norm(stem)
    # 与题干大面积重合 → 抓成了题干
    if len(v) >= 12 and s and v[:18] in s:
        return '抄题干'
    if t == 'choice':
        if not CHOICE.match(v):
            return '选择题答案不是选项'
        return ''
    if t == 'judge':
        if not JUDGE.match(v):
            return '判断题答案不是对错'
        return ''
    if t == 'fill':
        if len(v) > 80:
            return '填空答案过长'
        if CHOICE.match(v):
            return '填空答案写成选项字母'
        return ''
    # solve：长答案正常，只拦“明显是题面/套话/选项字母”
    if CHOICE.match(v):
        return '解答题答案写成选项字母'
    return ''


def judge_one(rid):
    base = os.path.join(HERE, 'data', '_replay_w%d' % os.getpid())
    os.makedirs(base, exist_ok=True)
    replay.WORK = base
    replay.TMPDB = os.path.join(base, 'replay.db')
    replay.TMPMEDIA = os.path.join(base, 'media')
    ret, log, rows = replay.replay(rid)
    lib = replay.load(replay.__dict__.get('REAL') and __import__('sqlite3').connect(replay.REAL), rid) if False else None
    import sqlite3
    conn = sqlite3.connect(replay.REAL)
    conn.row_factory = sqlite3.Row
    old = [dict(r) for r in conn.execute(
        "SELECT * FROM questions WHERE resource_id=? ORDER BY seq", (rid,)).fetchall()]
    conn.close()
    pairs, only_lib, only_box = replay.pair_rows(old, rows)
    out = []
    for o, q in pairs:
        a, b = norm(o.get('answer')), norm(q.get('answer'))
        if a == b:
            continue
        ja = junk(o, a, o.get('stem'))
        jb = junk(q, b, q.get('stem'))
        if ja and not jb:
            cls = '库坏→可用沙盒'
        elif jb and not ja:
            cls = '沙盒坏→保留库'
        elif ja and jb:
            cls = '两边都坏'
        else:
            cls = '都像答案但不同'
        out.append({'src_seq': o.get('src_seq') or o.get('seq'), 'qtype': o.get('qtype'),
                    'lib': a[:160], 'box': b[:160], 'lib_junk': ja, 'box_junk': jb,
                    'cls': cls, 'stem': norm(o.get('stem'))[:90]})
    return {'id': rid, 'lib': len(old), 'box': len(rows),
            'only_lib': len(only_lib), 'only_box': len(only_box), 'diffs': out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    d = json.load(open(BATCH, encoding='utf-8'))
    rids = [x['id'] for x in d['items'] if x.get('verdict') == '人工看']
    if a.limit:
        rids = rids[:a.limit]
    ts = time.strftime('%Y%m%d_%H%M')
    t0 = time.time()
    with mp.Pool(a.workers) as pool:
        res = pool.map(judge_one, rids)
    from collections import Counter
    print('\n=== 逐卷 ===')
    tot = Counter()
    for r in res:
        c = Counter(x['cls'] for x in r['diffs'])
        tot.update(c)
        print('%-8d 差异%2d  %s' % (r['id'], len(r['diffs']), dict(c)))
    print('\n=== 合计 ===')
    print(dict(tot), '耗时 %.0f 秒' % (time.time() - t0))
    pj = os.path.join('data', 'export', 'replay_manualjudge_%s.json' % ts)
    json.dump({'at': ts, 'elapsed': round(time.time() - t0, 1),
               'total': dict(tot), 'vols': res}, open(pj, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(pj)


if __name__ == '__main__':
    main()

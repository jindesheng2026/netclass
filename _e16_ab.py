# -*- coding: utf-8 -*-
"""D410 A/B：PARSE_QONEANS=0/1 两种引擎，同一批卷，答案与原卷内联真值的一致率
用法：python _e16_ab.py 739475 26255
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('PARSE_SECD406', '1')

truth = json.load(open(sorted(glob.glob(r'data/export/答案错位真值_*.json'))[-1], encoding='utf-8'))
items = {}
for v in truth['vols']:
    for i in v['items']:
        if i['truth']:
            items.setdefault(v['rid'], []).append(i)

from _e15_norm import canon


def run(rid, flag):
    os.environ['PARSE_QONEANS'] = flag
    import importlib
    import replay
    importlib.reload(replay)
    ret, log, rows = replay.replay(rid)
    by = {r['seq']: (r.get('answer') or '') for r in rows}
    ok = bad = miss = 0
    for i in items.get(rid, []):
        a = by.get(i['seq'])
        if a is None or a == '':
            miss += 1
        elif canon(a) == canon(i['truth']):
            ok += 1
        else:
            bad += 1
    print('  QONEANS=%s 题数=%d 答案数=%d ｜ 真值一致 %d / 不一致 %d / 缺 %d'
          % (flag, len(rows), sum(1 for r in rows if (r.get('answer') or '')), ok, bad, miss))
    return ok, bad, miss


rids = [int(x) for x in sys.argv[1:]] or [739475]
for rid in rids:
    print('== %s' % rid)
    run(rid, '0')
    run(rid, '1')

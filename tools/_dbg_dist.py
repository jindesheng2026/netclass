# -*- coding: utf-8 -*-
"""小样本摸底：cm3_ans2 在「可救卷」上的可用率 / 模式 / 可补量分布"""
import os, sys, json, random, sqlite3, collections
import multiprocessing as mp

DB = r'E:\jin\netclass\data\app.db'
os.chdir(r'E:\jin\netclass')
sys.path.insert(0, r'E:\jin\netclass')
sys.path.insert(0, r'E:\jin\netclass\tools')

import importlib.util
spec = importlib.util.spec_from_file_location('a2', r'E:\jin\netclass\tools\cm3_ans2.py')
a2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)
if '--strict' in sys.argv:
    a2.STRICT = True

def work(rid):
    c = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
    c.row_factory = sqlite3.Row
    try:
        mode, fills, info = a2.plan_for_rid(c, rid)
    except Exception as e:
        return rid, None, 0, {'why': 'exc:%s' % str(e)[:50]}
    finally:
        c.close()
    return rid, mode, len(fills), info

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    con = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
    rids = [x[0] for x in con.execute("""
        SELECT DISTINCT q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE """ + a2.G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0
        ORDER BY q.resource_id""")]
    con.close()
    random.seed(11)
    sample = random.sample(rids, min(n, len(rids)))
    whys = collections.Counter(); modes = collections.Counter(); miss = collections.Counter()
    tot_q = tot_fill = 0
    with mp.Pool(12) as pool:
        for rid, mode, nf, info in pool.imap_unordered(work, sample):
            whys[info.get('why')] += 1
            if mode:
                modes[mode] += 1
            for k, v in (info.get('miss') or {}).items():
                miss[k] += v
            tot_fill += nf
            tot_q += info.get('nq', 0)
    print(u'样本 %d 卷' % len(sample))
    print(u'why:', dict(whys))
    print(u'mode:', dict(modes))
    print(u'miss:', dict(miss))
    print(u'样本题量 %d，可补 %d（%.1f%%）' % (tot_q, tot_fill, 100.0 * tot_fill / max(tot_q, 1)))
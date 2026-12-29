# -*- coding: utf-8 -*-
"""golden 回归：抽取证据 + 判据 -> 与金标准比对
python tools/golden_run.py [--no-cache]
失败明细 data/export/golden_fail_<ts>.csv；边界日志 data/export/golden_log_<ts>.json
"""
import os, re, sys, json, shutil, sqlite3, collections, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, 'tools'))
import textkit, supfix
OUT = os.path.join(BASE, 'data', 'export')
CTX = os.path.join(OUT, '_golden_ctx')
os.makedirs(CTX, exist_ok=True)
NOCACHE = '--no-cache' in sys.argv
golden = json.load(open(os.path.join(OUT, 'golden_supfix.json'), encoding='utf-8'))
TMP = os.path.join(OUT, '_golden_tmp')

paths = {}
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
for rid in set(g['rid'] for g in golden):
    r = con.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
    paths[rid] = r[0] if r else None
con.close()


def ctx_of(rid):
    f = os.path.join(CTX, '%d.txt' % rid)
    if os.path.exists(f) and not NOCACHE:
        return open(f, encoding='utf-8').read()
    p = paths.get(rid)
    if not p or not os.path.exists(p):
        return None
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(p, TMP, 'g%d' % rid)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    t = ''.join(supfix.IMG2.sub('', x) for x in lines)
    open(f, 'w', encoding='utf-8').write(t)
    return t


fails = []
log = []
miss_ctx = 0
for g in golden:
    c = ctx_of(g['rid'])
    if c is None:
        miss_ctx += 1
        fails.append(dict(g, got='<无原卷>', why='源文件缺失'))
        continue
    up, _d = supfix.sup_ctx(c)
    tup, tdown = supfix.sup_ctx(g.get('ev') or g['before'])   # 证据 = 卷级 ∪ 整题级；约束 = 整题级下标
    got, hit, skip = supfix.fix_text(g['before'], up | tup, tdown)
    ok = got == g['expect']
    log.append({'qid': g['qid'], 'rid': g['rid'], 'field': g['field'], 'kind': g['kind'],
                'hit': hit, 'skip': dict(skip), 'ctx_up': len(up), 'ok': ok})
    if not ok:
        i = next((k for k in range(min(len(got), len(g['expect']))) if got[k] != g['expect'][k]), 0)
        fails.append(dict(g, got=got,
                          why='多改' if len(got) - len(g['expect']) > (0 if hit else 0) and got.count('\u00b2') + got.count('\u00b3') > g['expect'].count('\u00b2') + g['expect'].count('\u00b3') else '少改/差异',
                          pos=i))

ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
if fails:
    import csv
    fp = os.path.join(OUT, 'golden_fail_%s.csv' % ts)
    with open(fp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['qid', 'rid', 'field', 'kind', 'why', 'expect', 'got', 'before'])
        for f in fails:
            w.writerow([f['qid'], f['rid'], f['field'], f['kind'], f['why'], f['expect'], f['got'], f['before']])
    print('失败明细', fp)

sk = collections.Counter()
for l in log:
    for k, v in l['skip'].items():
        sk[k] += v
lp = os.path.join(OUT, 'golden_log_%s.json' % ts)
json.dump(log, open(lp, 'w', encoding='utf-8'), ensure_ascii=False)
print('golden %d 条：通过 %d，失败 %d，无原卷 %d' % (len(golden), len(golden) - len(fails), len(fails), miss_ctx))
print('判据触发：命中合计 %d 处，跳过 %s' % (sum(l['hit'] for l in log), dict(sk)))
print('边界日志', lp)

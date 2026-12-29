# -*- coding: utf-8 -*-
"""D12 同源卷交叉校验：题面指纹配对 -> 差异体检
python tools/_d12_src.py [--pair-only]
输出 data/export/D12_同源卷对_20261210.csv / D12_差异体检_20261210.csv
"""
import sqlite3, hashlib, collections, csv, re, os, sys, json
DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export'
IMG = re.compile(r'【IMG:[^】]*】')
WS = re.compile(r'[\s\u3000]+')
NON = re.compile(r'[^\u4e00-\u9fffA-Za-z0-9]')


def norm(s):
    s = IMG.sub('', s or '')
    s = WS.sub('', s)
    return NON.sub('', s)


def fpkey(s):
    n = norm(s)[:120]
    if len(n) < 4:
        return None
    return int(hashlib.md5(n.encode('utf-8')).hexdigest()[:7], 16)


cur = sqlite3.connect(DB).cursor()
meta = {}
for rid, name, subj, nq in cur.execute('select id,name,subject,question_count from resources'):
    meta[rid] = (name or '', subj or '', nq or 0)

papers = collections.defaultdict(list)   # rid -> [(qid, fp, nlen, nopt, hasans)]
print('读题...')
for rid, qid, stem, opts, hans in cur.execute(
        'select resource_id,id,stem,options,has_answer from questions order by resource_id'):
    k = fpkey(stem)
    if not k:
        continue
    nopt = 0
    if opts:
        try:
            nopt = len(json.loads(opts))
        except Exception:
            nopt = opts.count('【IMG:') + opts.count('"')
    papers[rid].append((qid, k, len(norm(stem)), nopt, int(hans or 0)))
print('卷 %d，题 %d' % (len(papers), sum(len(v) for v in papers.values())))

# 倒排 + df 剪枝
inv = collections.defaultdict(list)
for rid, qs in papers.items():
    for q in qs:
        inv[q[1]].append(rid)
df = {k: len(v) for k, v in inv.items()}
print('指纹 %d，df<=40 的 %d 条' % (len(df), sum(1 for v in df.values() if v <= 40)))
keep = {k for k, v in df.items() if v <= 40}

cand = collections.Counter()
for rid, qs in papers.items():
    fs = {q[1] for q in qs if q[1] in keep}
    if len(fs) < 3:
        continue
    for f in fs:
        for other in inv[f]:
            if other != rid:
                cand[(min(rid, other), max(rid, other))] += 1

pairs = []
for (a, b), share in cand.items():
    na, nb = len(papers[a]), len(papers[b])
    if share < 3 or share < 0.2 * min(na, nb):
        continue
    sa = {q[1] for q in papers[a] if q[1] in keep}
    sb = {q[1] for q in papers[b] if q[1] in keep}
    jac = len(sa & sb) / len(sa | sb)
    if jac >= 0.45:
        pairs.append((a, b, na, nb, round(jac, 3), share))
pairs.sort(key=lambda x: -x[4])
print('同源对 %d（涉及卷 %d）' % (len(pairs), len({p[0] for p in pairs} | {p[1] for p in pairs})))

wp = os.path.join(OUT, 'D12_同源卷对_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rid_a', 'rid_b', 'name_a', 'name_b', 'nq_a', 'nq_b', 'jaccard', 'share'])
    for a, b, na, nb, jac, sh in pairs:
        w.writerow([a, b, meta[a][0], meta[b][0], na, nb, jac, sh])
print('写出', wp)

if '--pair-only' in sys.argv:
    sys.exit()

# 差异体检
diffrows = []
for a, b, na, nb, jac, sh in pairs:
    qa = {q[1]: q for q in papers[a]}
    qb = {q[1]: q for q in papers[b]}
    common = set(qa) & set(qb)
    only_a = [qa[k] for k in qa.keys() - common]
    only_b = [qb[k] for k in qb.keys() - common]
    if only_a:
        diffrows.append([a, b, meta[a][0][:36], meta[b][0][:36], 'B丢题', len(only_a), jac])
    if only_b:
        diffrows.append([a, b, meta[a][0][:36], meta[b][0][:36], 'A丢题', len(only_b), jac])
    ansfix = optfix = trunc = 0
    for k in common:
        x, y = qa[k], qb[k]
        if x[4] != y[4]:
            ansfix += 1
        if min(x[3], y[3]) < 4 <= max(x[3], y[3]):
            optfix += 1
        if max(x[2], y[2]) > 0 and abs(x[2] - y[2]) / max(x[2], y[2]) > 0.3:
            trunc += 1
    if ansfix:
        diffrows.append([a, b, meta[a][0][:36], meta[b][0][:36], '答案有无不一致', ansfix, jac])
    if optfix:
        diffrows.append([a, b, meta[a][0][:36], meta[b][0][:36], '选项项数跨4', optfix, jac])
    if trunc:
        diffrows.append([a, b, meta[a][0][:36], meta[b][0][:36], '题干长度差>30%', trunc, jac])

wd = os.path.join(OUT, 'D12_差异体检_20261210.csv')
with open(wd, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rid_a', 'rid_b', 'name_a', 'name_b', '差异类型', '条数', 'jaccard'])
    w.writerows(diffrows)
print('写出', wd, len(diffrows), '条')
ct = collections.Counter((r[4], r[0] == r[0]) for r in diffrows)
for k, v in collections.Counter(r[4] for r in diffrows).items():
    print('  %-14s 对次 %d 涉及条 %d' % (k, v, sum(r[5] for r in diffrows if r[4] == k)))

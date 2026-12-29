# -*- coding: utf-8 -*-
"""七上数学入库：dry run（解析 31 卷 + 全库指纹查重 + 拟入库清单），不写库"""
import os, re, sys, csv, json, time, sqlite3, zipfile

sys.path.insert(0, r'E:\jin\netclass')
sys.path.insert(0, r'E:\jin\netclass\tools')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
import origcheck as OC
import dedupe as DD

MEDIA = r'E:\jin\netclass\data\export\_d8a_media'
os.makedirs(MEDIA, exist_ok=True)
P.MEDIA_DIR = MEDIA

import _d7a_run as R   # 复用 core_of / kind_of / merge_dup_by_num / answer_from_file / page_count

F = r'E:\jin\netclass\data\export\D7A_最终判定_20261209_150537.csv'
rows = list(csv.DictReader(open(F, encoding='utf-8-sig')))
ok = [r for r in rows if r['kind'] == 'paper' and r['verdict'] == '可入库']
print('可入库卷 %d' % len(ok))

# 同目录答案文件索引
groups = {}
for r in ok:
    groups.setdefault(os.path.dirname(r['path']), []).append(r['path'])
amap_files = {}
for d in groups:
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if not f.lower().endswith(('.pdf', '.docx', '.doc')):
            continue
        nm = os.path.splitext(f)[0]
        if R.kind_of(nm) == 'answer':
            amap_files.setdefault((d, R.core_of(nm)), []).append(p)

con = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
con.row_factory = sqlite3.Row

result = []
t0 = time.time()
for i, r in enumerate(ok, 1):
    p = r['path']
    nm = os.path.splitext(os.path.basename(p))[0]
    rid = -800000 - i
    rr = {'id': rid, 'path': p, 'name': os.path.basename(p),
          'ext': os.path.splitext(p)[1].lower(), 'subject': '数学', 'unit': ''}
    st, qs, msg, qual = P.parse_resource(rr)[:4]
    n_dup2 = 0
    if qs:
        qs, n_dup2 = R.merge_dup_by_num(qs)
    # 答案
    nans_in = 0
    for q in qs:
        a = (q.get('answer') or '').strip()
        if a:
            sane, _w = P._ans_sane(q, a, why=True) if isinstance(q.get('answer'), str) else (False, '')
            if sane:
                nans_in += 1
            else:
                q['answer'] = None
    src = '卷内' if nans_in else '无'
    d = os.path.dirname(p)
    ap = (amap_files.get((d, R.core_of(nm))) or [None])[0]
    if ap:
        amap, _a, _b, _c = R.answer_from_file(ap, '数学')
        if amap:
            for q in qs:
                if (q.get('answer') or '').strip():
                    continue
                k = q.get('_num')
                if k is None or k not in amap:
                    continue
                v = amap[k]
                sane, _w = P._ans_sane(q, v, why=True)
                if sane:
                    q['answer'] = v
                    src = ('卷内+配对' if nans_in else '配对')
    nans = sum(1 for q in qs if (q.get('answer') or '').strip())
    # 对照
    try:
        pairs, verdict = OC.check_file(p, qs, subsup=False)
    except Exception as e:
        pairs, verdict = [], 'err'
    hit = sum(1 for _s, _n, c in pairs if c >= OC.MINCOV)
    cov = hit / max(1, len(pairs))
    # 查重
    dups = DD.check_questions(con, qs)
    # 拟名
    same = r['same']
    newname = nm
    if same == '同名异卷':
        newname = nm + '（新增·七上）'
    result.append(dict(src_path=p, src_name=nm, new_name=newname, same=same,
                       npages=r['npages'], nq=len(qs), nans=nans, nsrc=src,
                       merge_dup=n_dup2, cov='%.0f' % (cov * 100),
                       dupn=len(dups), strict=r['strict'],
                       msg=(msg or '')[:60],
                       detail=[{'seq': q['seq'], 'num': q.get('_num'), 'qtype': q.get('qtype'),
                                'ans': (q.get('answer') or '')[:40], 'stem': (q.get('stem') or '')[:70],
                                'opts': len(q.get('options') or [])} for q in qs],
                       dups=dups))
    print('[%2d] %-46s nq=%-3d ans=%-3d 查重命中=%-2d %s' % (i, newname[:44], len(qs), nans, len(dups), src))

con.close()
ts = time.strftime('%Y%m%d_%H%M%S')
jp = r'E:\jin\netclass\data\backup\D8A_入库dry_%s.json' % ts
json.dump(result, open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
cp = r'E:\jin\netclass\data\export\D8A_入库dry清单_%s.csv' % ts
with open(cp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['序号', '拟入库名', '原文件名', '与库关系', '页数', '题数', '答案数', '答案来源', '合并重复题', '对照率%', '查重命中', '序号严格', '源路径'])
    for k, x in enumerate(result, 1):
        w.writerow([k, x['new_name'], x['src_name'], x['same'], x['npages'], x['nq'], x['nans'],
                    x['nsrc'], x['merge_dup'], x['cov'], x['dupn'], x['strict'], x['src_path']])
print('\nJSON ->', jp)
print('清单 ->', cp)
print('总题 %d，有答案 %d（%.0f%%），查重命中合计 %d' % (
    sum(x['nq'] for x in result), sum(x['nans'] for x in result),
    100 * sum(x['nans'] for x in result) / max(1, sum(x['nq'] for x in result)),
    sum(x['dupn'] for x in result)))

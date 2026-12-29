# -*- coding: utf-8 -*-
"""分析 review 挂起卷：重复率分布 + 重复指向哪"""
import sqlite3, os, json, collections
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
rows = list(c.execute("select rid,nq,n_dup,dup_detail from ingest_pending where status='wait'"))
print('待确认卷 %d' % len(rows))
buck = collections.Counter()
for r in rows:
    ratio = (r['n_dup'] or 0) / max(r['nq'] or 1, 1)
    b = '100%' if ratio >= 0.999 else '>=90%' if ratio >= 0.9 else '>=70%' if ratio >= 0.7 else '>=40%' if ratio >= 0.4 else '>0' if ratio > 0 else '0'
    buck[b] += 1
print('重复率分布:', dict(buck))

# 重复指向：dup_rid 是否也在本目录
in_dir = 0; out_dir = 0; missing = 0
duprids = collections.Counter()
for r in rows[:400]:
    try:
        dd = json.loads(r['dup_detail'] or '[]')
    except Exception:
        continue
    for x in dd:
        duprids[x.get('dup_rid')] += 1
paths = {}
for rid in duprids:
    row = c.execute('select path from resources where id=?', (rid,)).fetchone()
    paths[rid] = row[0] if row else None
for rid, n in duprids.most_common(300):
    p = paths.get(rid)
    if p is None: missing += n
    elif p.startswith('D:\\资料库\\01 教学资源\\初中\\七年级\\数学'): in_dir += n
    else: out_dir += n
print('重复指向(前300卷): 本目录内 %d 条 / 目录外 %d 条 / 不存在 %d 条' % (in_dir, out_dir, missing))
print('被引最多的 5 个来源卷:')
for rid, n in duprids.most_common(5):
    p = paths.get(rid) or '(不存在)'
    print('  rid=%s %d 次 %s' % (rid, n, p[-70:]))
c.close()

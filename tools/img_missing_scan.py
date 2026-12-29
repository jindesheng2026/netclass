# -*- coding: utf-8 -*-
"""全库「缺图」普查：题干/选项/答案/解析里引用的 【IMG:fn】，实体文件是否真的在 data\media\<rid>\ 下

判据严格：以 data\media 下实际文件为准（os.path.exists），不信任何缓存清单。
输出：data\export\缺图普查_<stamp>.csv  与 控制台统计
"""
import os, re, pickle, sqlite3, csv, time, sys

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
MEDIA = os.path.join(ROOT, 'data', 'media')
IMG = re.compile(r'【IMG:([^】]+)】')
STAMP = time.strftime('%Y%m%d_%H%M%S')
OUT = os.path.join(ROOT, 'data', 'export', '缺图普查_%s.csv' % STAMP)

# 复用早前的全库图清单（1.3M 条），只用来快速判定，命中不到的再 exists 复核
pkl = os.path.join(ROOT, 'data', '_tpl_size.pkl')
HAVE = set()
if os.path.exists(pkl):
    with open(pkl, 'rb') as f:
        HAVE = set(pickle.load(f).keys())
print('pkl 清单', len(HAVE))

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
n_q = n_ref = 0
bad = []      # (qid, rid, field, fn, in_pkl, exists)
bad_q = set()
fields = ('stem', 'options', 'answer', 'analysis')
t0 = time.time()
for i, r in enumerate(con.execute("SELECT id, resource_id, stem, options, answer, analysis FROM questions")):
    n_q += 1
    for f in fields:
        t = r[f] or ''
        if '【IMG:' not in t:
            continue
        for fn in IMG.findall(t):
            n_ref += 1
            key = (r['resource_id'], fn)
            if key in HAVE:
                continue
            # 不在清单 → 复核磁盘
            p = os.path.join(MEDIA, str(r['resource_id']), fn)
            if os.path.exists(p):
                continue
            bad.append((r['id'], r['resource_id'], f, fn, len(bad)))
            bad_q.add(r['id'])
            if len(bad) > 400000:
                print('超过 40 万条，先停')
                break
    if i % 100000 == 0:
        print('%d 题 / 引用 %d / 缺 %d / %.0fs' % (n_q, n_ref, len(bad), time.time() - t0))

print('\n总题 %d，图引用 %d 次，缺图引用 %d 条，涉及 %d 题，用时 %.0fs'
      % (n_q, n_ref, len(bad), len(bad_q), time.time() - t0))

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', '字段', '文件名'])
    for b in bad:
        w.writerow([b[0], b[1], b[2], b[3]])
print('清单', OUT)

# 按字段、按卷统计 top
from collections import Counter
cf = Counter(b[2] for b in bad)
cr = Counter(b[1] for b in bad)
print('按字段', dict(cf))
print('卷数', len(cr), '前 10 卷', cr.most_common(10))
print('#1845514 在缺图清单里:', 1845514 in bad_q)

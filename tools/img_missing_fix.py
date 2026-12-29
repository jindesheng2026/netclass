# -*- coding: utf-8 -*-
"""缺图 4,485 条：按渲染真实取的名（wmf/emf→同名 png）复核，能在别的卷目录找到的复制到本卷目录；
找不到的列清单（交给页面兜底占位）。默认 dry，--apply 才复制。"""
import os, csv, re, shutil, collections, json, sys, time

ROOT = r'E:\jin\netclass'
CSV = os.path.join(ROOT, 'data', 'export', '缺图普查_20261208_174320.csv')
MEDIA = os.path.join(ROOT, 'data', 'media')
PFX = re.compile(r'^p(\d+)_')
APPLY = '--apply' in sys.argv

def media_name(fn):
    root, ext = os.path.splitext(fn)
    return root + '.png' if ext.lower() in ('.wmf', '.emf') else fn

rows = []
with open(CSV, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows.append((int(r['qid']), int(r['rid']), r['字段'], r['文件名']))

cat = collections.Counter()
copied, miss = [], []
for qid, rid, field, fn in rows:
    name = media_name(fn)
    dst = os.path.join(MEDIA, str(rid), name)
    if os.path.exists(dst):
        cat['本卷已有(渲染可用)'] += 1
        continue
    m = PFX.match(fn)
    src = None
    if m:
        p = os.path.join(MEDIA, m.group(1), name)
        if os.path.exists(p):
            src = p
    if src:
        cat['他卷可复制'] += 1
        if APPLY:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if not os.path.exists(dst):
                shutil.copy2(src, dst)
        copied.append((qid, rid, field, fn, src, dst))
    else:
        cat['真缺'] += 1
        miss.append((qid, rid, field, fn))

print(cat)
print('真缺涉及题', len(set(x[0] for x in miss)), '真缺按字段',
      collections.Counter(x[2] for x in miss).most_common())
print('真缺按扩展名', collections.Counter(os.path.splitext(x[3])[1].lower() for x in miss).most_common())
print('\n真缺样例')
for x in miss[:10]:
    print(x)
stamp = time.strftime('%Y%m%d_%H%M%S')
out = os.path.join(ROOT, 'data', 'export', '缺图_真缺_%s.csv' % stamp)
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['qid', 'rid', '字段', '文件名'])
    for x in miss: w.writerow(list(x))
print('\n真缺清单', out, len(miss))
json.dump({'copied': copied, 'missing': miss},
          open(os.path.join(ROOT, 'data', 'export', '缺图_处置_%s.json' % stamp), 'w', encoding='utf-8'), ensure_ascii=False)
print('APPLY' if APPLY else 'dry run（加 --apply 执行复制）')

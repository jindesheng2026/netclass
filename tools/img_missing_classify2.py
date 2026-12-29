# -*- coding: utf-8 -*-
"""缺图分类 v2：文件名前缀 p<rid>_ 推断图所属卷目录，再看实体是否在；不在才算真缺"""
import os, csv, re, collections, json

ROOT = r'E:\jin\netclass'
CSV = os.path.join(ROOT, 'data', 'export', '缺图普查_20261208_174320.csv')
MEDIA = os.path.join(ROOT, 'data', 'media')
PFX = re.compile(r'^p(\d+)_')

rows = []
with open(CSV, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows.append((int(r['qid']), int(r['rid']), r['字段'], r['文件名']))

cat = collections.Counter()
found, lost = [], []
for qid, rid, field, fn in rows:
    if os.path.exists(os.path.join(MEDIA, str(rid), fn)):
        cat['本卷目录就有'] += 1
        continue
    m = PFX.match(fn)
    cand = []
    if m:
        cand.append(int(m.group(1)))
    for x in cand:
        p = os.path.join(MEDIA, str(x), fn)
        if os.path.exists(p):
            cat['别的卷目录有（前缀可定位）'] += 1
            found.append((qid, rid, field, fn, x))
            break
    else:
        # 兜底：在 media 下按文件名反查（限该前缀目录）
        hit = None
        for x in cand:
            d = os.path.join(MEDIA, str(x))
            if os.path.isdir(d) and fn in os.listdir(d):
                hit = x
                break
        if hit is None:
            cat['真缺'] += 1
            lost.append((qid, rid, field, fn))

print(cat)
print('\n可救回（前 12）')
for x in found[:12]:
    print(x)
print('\n真缺（前 12）')
for x in lost[:12]:
    print(x)
print('\n真缺扩展名', collections.Counter(os.path.splitext(x[3])[1].lower() for x in lost).most_common())
print('可救回扩展名', collections.Counter(os.path.splitext(x[3])[1].lower() for x in found).most_common())
print('可救回涉及题数', len(set(x[0] for x in found)), '真缺涉及题数', len(set(x[0] for x in lost)))
json.dump({'found_other': found, 'missing': lost},
          open(os.path.join(ROOT, 'data', 'export', '缺图分类_20261208.json'), 'w', encoding='utf-8'), ensure_ascii=False)

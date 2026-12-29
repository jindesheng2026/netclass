# -*- coding: utf-8 -*-
"""缺图 4,485 条分类：能不能在同库别的卷目录里找到同名文件"""
import os, csv, pickle, collections, json, time

ROOT = r'E:\jin\netclass'
CSV = os.path.join(ROOT, 'data', 'export', '缺图普查_20261208_174320.csv')
PKL = os.path.join(ROOT, 'data', '_tpl_size.pkl')
MEDIA = os.path.join(ROOT, 'data', 'media')

rows = []
with open(CSV, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows.append((int(r['qid']), int(r['rid']), r['字段'], r['文件名']))
print('缺图条目', len(rows))

with open(PKL, 'rb') as f:
    d = pickle.load(f)
rev = collections.defaultdict(list)
for (rid, fn) in d.keys():
    rev[fn].append(rid)
print('pkl 文件', len(d), '去重文件名', len(rev))

cat = collections.Counter()
found = []
lost = []
for qid, rid, field, fn in rows:
    if os.path.exists(os.path.join(MEDIA, str(rid), fn)):
        cat['已在磁盘(清单一度失真)'] += 1
        continue
    others = [x for x in rev.get(fn, []) if x != rid]
    if others:
        cat['别的卷目录有同名'] += 1
        found.append((qid, rid, field, fn, others[0]))
    else:
        cat['真缺'] += 1
        lost.append((qid, rid, field, fn))

print(cat)
print('\n别的卷目录有同名（前 10）')
for x in found[:10]:
    print(x)
print('\n真缺（前 10）')
for x in lost[:10]:
    print(x)

json.dump({'found_other': found, 'missing': lost}, open(os.path.join(ROOT, 'data', 'export', '缺图分类_20261208.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# 扩展名分布
print('\n真缺按扩展名', collections.Counter(os.path.splitext(x[3])[1].lower() for x in lost).most_common())
print('有同名按扩展名', collections.Counter(os.path.splitext(x[3])[1].lower() for x in found).most_common())

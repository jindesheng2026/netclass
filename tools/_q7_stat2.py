# -*- coding: utf-8 -*-
import csv, re, collections, os
P = r'E:\jin\netclass\data\export\Q7_删除前_卷名册_20261210.csv'
SKIP = re.compile(r'答题卡|知识梳理|知识清单|知识点|讲义|学案|教案|复习提纲|思维导图|必刷题|一遍过|五三|教材全解|整书')
rows = list(csv.DictReader(open(P, encoding='utf-8-sig')))
print('卷 %d' % len(rows))
print('ext:', dict(collections.Counter(r['ext'] for r in rows)))
print('parse_status:', dict(collections.Counter(r['parse_status'] for r in rows)))
print('题数0 的卷:', sum(1 for r in rows if (r['question_count'] or '0') in ('0', '', 'None')))
print('题数总和:', sum(int(r['question_count'] or 0) for r in rows))
hit = [r for r in rows if SKIP.search(r['name']) or SKIP.search(os.path.dirname(r['path']).replace(os.path.dirname(r['path']).split('\\')[-1], ''))]
hit2 = [r for r in rows if SKIP.search(r['name'])]
print('文件名命中跳过词:', len(hit2), '其中题>0 的:', sum(1 for r in hit2 if int(r['question_count'] or 0) > 0))
for r in hit2[:8]:
    print('   ', r['question_count'], r['name'][:60])
print()
print('grade 分布:', dict(collections.Counter(r['grade'] for r in rows)))
print('book_term 分布:', dict(collections.Counter(r['book_term'] for r in rows)))

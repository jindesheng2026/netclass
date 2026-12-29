# -*- coding: utf-8 -*-
"""用已扫的图尺寸表找「整页大图」卷 = 扫描件的强特征（w≥1000 且 h≥1300）"""
import pickle, collections, sqlite3, os

ROOT = r'E:\jin\netclass'
with open(os.path.join(ROOT, 'data', '_tpl_size.pkl'), 'rb') as f:
    d = pickle.load(f)
print('图', len(d))

big = collections.Counter()
for (rid, fn), (w, h) in d.items():
    if w >= 1000 and h >= 1300:
        big[rid] += 1
print('含整页大图的卷', len(big))

con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row
rows = [(rid, n) for rid, n in big.items() if n >= 2]
print('≥2 张整页大图的卷', len(rows))

info = []
for rid, n in rows:
    r = con.execute('SELECT id,name,subject,grade,ext,parse_status,question_count,answer_count,path,size FROM resources WHERE id=?', (rid,)).fetchone()
    if r:
        info.append((rid, n, r['subject'], r['grade'], r['parse_status'], r['question_count'], r['answer_count'], r['ext'], (r['name'] or '')[:40]))
print('\n前 20:')
for x in info[:20]:
    print(' ', x)
math = [x for x in info if x[2] and '数学' in x[2]]
print('\n其中数学卷', len(math))
import collections as C
print('数学按年级', C.Counter(x[3] for x in math).most_common())
print('数学按状态', C.Counter(x[4] for x in math).most_common())

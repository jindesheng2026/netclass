# -*- coding: utf-8 -*-
import csv, glob, os, sys, sqlite3, re
sys.stdout.reconfigure(encoding='utf-8')
f = sorted(glob.glob(r'E:\jin\netclass\data\export\D7A_七上数学_*.csv'))[-1]
rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
paper = [r for r in rows if r['kind'] == 'paper' and int(r['nbank'] or 0) > 0]
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('库内同名卷的 path（抽 12 个）：')
for r in paper[:12]:
    b = con.execute('SELECT id,path,name,question_count,answer_count,parse_status FROM resources WHERE name=?',
                    (os.path.basename(r['path']),)).fetchone()
    if b:
        print('  新 nq=%-3s 库q=%-3s %-9s %s' % (r['nq'], b['question_count'], b['parse_status'],
                                               (b['path'] or '')[:62]))
print('\n库内同名的 path 是否都在同一目录树：')
from collections import Counter
pref = Counter()
for r in paper:
    b = con.execute('SELECT path FROM resources WHERE name=? LIMIT 1', (os.path.basename(r['path']),)).fetchone()
    if b:
        p = (b['path'] or '').split('\\')
        pref['\\'.join(p[:2])] += 1
for k, v in pref.most_common():
    print('  %-40s %d' % (k[:40], v))

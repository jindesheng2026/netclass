# -*- coding: utf-8 -*-
import csv, glob, os, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
f = sorted(glob.glob(r'E:\jin\netclass\data\export\D7A_七上数学_*.csv'))[-1]
rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
paper = [r for r in rows if r['kind'] == 'paper']
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

buckets = {'库内无同名': [], '题数≈库(0.9-1.1)': [], '略多(1.1-1.5)': [], '明显欠切(>1.5)': [], '新<库(<0.9)': []}
for r in paper:
    nq, nb = int(r['nq'] or 0), int(r['nbank'] or 0)
    if nb == 0:
        buckets['库内无同名'].append(r)
    elif nb * 0.9 <= nq <= nb * 1.1:
        buckets['题数≈库(0.9-1.1)'].append(r)
    elif nq > nb * 1.5:
        buckets['明显欠切(>1.5)'].append(r)
    elif nq > nb:
        buckets['略多(1.1-1.5)'].append(r)
    else:
        buckets['新<库(<0.9)'].append(r)
for k, v in buckets.items():
    print('%-16s %3d 卷' % (k, len(v)))

print('\n明显欠切（库内题数不到新解析 2/3）前 15：')
for r in sorted(buckets['明显欠切(>1.5)'], key=lambda x: -int(x['nq'] or 0))[:15]:
    b = con.execute('SELECT id,question_count,answer_count,parse_status FROM resources WHERE name=? LIMIT 1',
                    (os.path.basename(r['path']),)).fetchone()
    print('  新%3s 库%3s 答%3s  %-9s %s' % (r['nq'], b['question_count'], b['answer_count'],
                                         b['parse_status'], r['name'][:44]))
print('\n库内无同名（13 卷）明细：')
for r in buckets['库内无同名']:
    print('  %-6s nq=%-3s cov=%-4s strict=%-8s %s' % (r['verdict'], r['nq'], r['cov'],
                                                   (r['strict'] or '')[:8], r['name'][:40]))

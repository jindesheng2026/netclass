# -*- coding: utf-8 -*-
"""影子重解析 53644：不写库，只把新解析结果和库里 893 题对着看"""
import sys, os, re, sqlite3, time
sys.path.insert(0, r'E:\jin\netclass')
import parser

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
r = dict(con.execute('SELECT * FROM resources WHERE id=53644').fetchone())

t0 = time.time()
out = parser.parse_resource(r)
status, qs, msg = out[0], out[1], out[2]
print('影子解析：status=%s 题数=%d msg=%r 耗时 %.1fs' % (status, len(qs), msg, time.time() - t0))

old = {x['seq']: x['stem'] or '' for x in con.execute(
    'SELECT seq, stem FROM questions WHERE resource_id=53644')}
print('库里题数', len(old))

# 粘连判据：两个数字之间无运算符/空格
GLUE = re.compile(r'\d\.\d{1,2}\d\.\d')
def n_glue(txts):
    return sum(1 for t in txts if GLUE.search(t or ''))

newstem = [q.get('stem') or '' for q in qs]
print('\n数字粘连（0.90.03）：旧 %d / 新 %d' % (n_glue(old.values()), n_glue(newstem)))

print('\n=== 新解析里含 0.4x 的题 ===')
for q in qs:
    if '0.4x' in (q.get('stem') or ''):
        print('  q%-4d %r' % (q.get('seq', 0), q['stem'][:90]))

print('\n=== 新解析里含 1995 的题 ===')
for q in qs:
    if '1995' in (q.get('stem') or ''):
        print('  q%-4d %r' % (q.get('seq', 0), q['stem'][:90]))

print('\n=== 前 15 题：旧 vs 新 ===')
n_old = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=53644').fetchone()[0]
for i in range(1, min(16, len(qs) + 1)):
    a = (old.get(i) or '')[:56]
    b = (qs[i - 1].get('stem') or '')[:56]
    print('  %2d 旧 %r' % (i, a))
    print('     新 %r' % b)

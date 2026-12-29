# -*- coding: utf-8 -*-
"""看 parse_lines 收到的原始行（前 20 行），定位题干行为何没进 chunk"""
import sys, os
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 19098
ores = parser.parse_lines
done = []

def spy(lines, *a, **k):
    if not done:
        done.append(1)
        print('=== parse_lines 收到 %d 行，前 22 行：' % len(lines))
        for i, l in enumerate(lines[:22]):
            print('%3d| %s' % (i, l))
    return ores(lines, *a, **k)

parser.parse_lines = spy
r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
res = parser.parse_resource(dict(r))
print('题数', len(res[1]))
print('--- 第1题 ---')
for q in res[1][:2]:
    print(q['qtype'], '|', (q['stem'] or '')[:80].replace('\n', ' / '))
    print('  opts', q['options'][:4])

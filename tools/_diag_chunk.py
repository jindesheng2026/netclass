# -*- coding: utf-8 -*-
"""偷看 _build_question 收到的 chunk（定位选项没拆、题干错位的真实输入）"""
import sys, os
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 19098
start = int(sys.argv[2]) if len(sys.argv) > 2 else 1
stop = int(sys.argv[3]) if len(sys.argv) > 3 else 3
orig = parser._build_question

def spy(num, chunk, *a, **k):
    q = orig(num, chunk, *a, **k)
    if start <= num <= stop:
        print('=== num', num, ' lines', len(chunk))
        for l in chunk:
            print('   |', repr(l))
        if q:
            print('   -> stem:', (q['stem'] or '')[:70].replace('\n', ' / '))
            print('   -> opts:', q['options'][:4])
        else:
            print('   -> None')
    return q

parser._build_question = spy
r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
res = parser.parse_resource(dict(r))
print('题数', len(res[1]), 'msg', res[2])

# -*- coding: utf-8 -*-
"""打印某卷题干区里「孤立题号」及其上下文，看判据为什么被触发"""
import sys, os
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 9346
orig = parser.reorder_lone_numbers
def spy(lines, **k):
    nums = [i for i, l in enumerate(lines) if parser._lone_num_line(l)]
    print('题干区行数', len(lines), '孤立题号', len(nums), '题号行', len([l for l in lines if parser.NUM_LINE.match(l)]))
    for i in nums[:15]:
        prev = lines[i-1] if i else ''
        nxt = lines[i+1] if i + 1 < len(lines) else ''
        flag = 'STUCK' if (prev and not parser.OPT_LINE.match(prev) and not parser.NUM_LINE.match(prev)
                           and __import__('re').match(r'^\s*[AＡ]\s*[.．、)）:：]', nxt or '')) else ''
        print('  %4d %-6s prev=%-30s | self=%-8s | next=%s' % (i, flag, prev[:30], lines[i][:8], nxt[:30]))
    return orig(lines, **k)
parser.reorder_lone_numbers = spy
r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
res = parser.parse_resource(dict(r))
print('题数', len(res[1]))

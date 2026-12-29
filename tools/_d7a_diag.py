# -*- coding: utf-8 -*-
import os, sys, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
P.MEDIA_DIR = r'E:\jin\netclass\data\export\_d7a_media'

F = sys.argv[1]
r = {'id': -777, 'path': F, 'name': os.path.basename(F),
     'ext': os.path.splitext(F)[1].lower(), 'subject': '数学', 'unit': ''}
st, qs, msg, qual = P.parse_resource(r)[:4]
print('status=%s nq=%d msg=%s' % (st, len(qs), msg))
nums = [q.get('_num') for q in qs]
print('题号序列：', nums)
dups = sorted({n for n in nums if n and nums.count(n) > 1}, key=lambda x: (len(str(x)), str(x)))
print('重复题号：', dups)
for q in qs:
    if q.get('_num') in dups:
        print('  #%-3s _num=%-3s %r  ans=%r' % (q['seq'], q['_num'],
              (q['stem'] or '')[:40].replace('\n', ' '), (q.get('answer') or '')[:20]))
# 看答案段起点是否被识别
import textkit
lines, _i = textkit.extract_text_lines(F, None, 'diag')
print('\n文本行数 %d，末尾 12 行：' % len(lines))
for ln in lines[-12:]:
    print('   ', (ln or '')[:60])

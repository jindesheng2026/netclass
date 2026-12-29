# -*- coding: utf-8 -*-
"""单卷诊断：python tools/_d7b_diag.py [序号|不传=列清单]"""
import os, sys, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
P.MEDIA_DIR = r'E:\jin\netclass\data\export\_d7b_media'

ROOT = r'D:\资料库\04 待归类\新增初中数学试卷\七下数学'
allp = []
for _r, _d, _fs in os.walk(ROOT):
    for _f in _fs:
        if _f.lower().endswith('.pdf'):
            allp.append(os.path.join(_r, _f))
allp.sort()
for i, p in enumerate(allp, 1):
    print('%2d %s' % (i, os.path.basename(p)))
kw = sys.argv[1] if len(sys.argv) > 1 else ''
if not kw:
    sys.exit(0)
F = allp[int(kw) - 1] if kw.isdigit() else [p for p in allp if kw in os.path.basename(p)][0]
print('\n=== %s ===' % os.path.basename(F))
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
              (q['stem'] or '')[:44].replace('\n', ' '), (q.get('answer') or '')[:22]))
import textkit
lines, _i = textkit.extract_text_lines(F, None, 'diag')
print('\n文本行数 %d，末尾 10 行：' % len(lines))
for ln in lines[-10:]:
    print('   ', (ln or '')[:64])

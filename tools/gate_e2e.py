# -*- coding: utf-8 -*-
r"""gate_e2e.py —— 直接调业务抽题函数 pick_questions，验证闸在真实路径上生效"""
import os, sys
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import app, db

bad = set(r['rid'] for r in db.qall('select rid from pool_block where active=1'))
print('闸内卷数:', len(bad))
hit = 0
for grade, subject in (('八年级', '数学'), ('七年级', '数学'), ('九年级', '数学'), ('八年级', '物理')):
    qs = app.pick_questions(1, grade, subject, '', 12)
    ids = [q['resource_id'] for q in qs]
    b = [x for x in ids if x in bad]
    hit += len(b)
    print('%-4s %-2s 抽到 %2d 题 | 来自闸内卷 %d 题 | 样例 #%s %s' % (
        grade, subject, len(qs), len(b), qs[0]['id'] if qs else '-',
        (qs[0]['stem'][:40].replace('\n', ' ') if qs else '')))
    for q in qs:
        if q['resource_id'] in bad:
            print('   !!! 漏网 #%s 卷%s %s' % (q['id'], q['resource_id'], q['stem'][:50]))
print()
print('闸内漏网合计:', hit)
db.close()

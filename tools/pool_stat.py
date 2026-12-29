# -*- coding: utf-8 -*-
"""统计各册各单元可用题量，判断组卷是否会题量不足"""
import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app as A, bnu, redeem

for grade, term in [('七年级', '上册'), ('七年级', '下册'), ('八年级', '上册'),
                    ('八年级', '下册'), ('九年级', '上册'), ('九年级', '下册')]:
    redeem.term_cache[0] = term
    pool, soft = redeem._load_pool(grade, '数学')
    tot = {k: len(v) for k, v in pool.items()}
    tots = {k: len(v) for k, v in soft.items()}
    print('%s%s 严格池 %s 合计 %d | 宽松池 合计 %d' %
          (grade, term, tot, sum(tot.values()), sum(tots.values())))
    for no, name, kws in bnu.units(grade, term):
        c = {}
        for k, v in pool.items():
            c[k] = sum(1 for q in v if any(w in q['hay'] for w in kws))
        need = {'choice': 20, 'fill': 12, 'calc': 4, 'solve': 14}
        flag = ''.join('!' if c[k] < need[k] else '.' for k in need)
        print('   %s %-14s 选%-5d填%-5d计%-4d解%-5d  %s' % (no, name, c['choice'], c['fill'], c['calc'], c['solve'], flag))

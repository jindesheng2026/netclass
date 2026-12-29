# -*- coding: utf-8 -*-
"""对比：同一卷，subsup=True（字符级重建）与 False 读出来的样子"""
import sys, re, time
sys.path.insert(0, r'E:\jin\netclass')
import textkit

P = r'D:\资料库\01 教学资源\计算训练\初一计算训练\计算1000题-初一.pdf'
for subsup in (False, True):
    t0 = time.time()
    lines, _ = textkit.extract_text_lines(P, r'E:\jin\netclass\data\media\_probe53644',
                                          'p53644', subsup=subsup)
    print('\n===== subsup=%s  行数 %d  耗时 %.1fs =====' % (subsup, len(lines), time.time() - t0))
    n = 0
    for t in lines:
        if t and re.search(r'[-－]?6.*÷|[（(]-6', t):
            print('  %r' % t[:90])
            n += 1
            if n >= 5:
                break
    # 找 0.4x
    for t in lines:
        if '0.4x' in (t or ''):
            print('  [0.4x] %r' % t[:90])

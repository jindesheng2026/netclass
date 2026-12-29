# -*- coding: utf-8 -*-
"""OCR 抽样：对 D240 备份的原图（已知图里带答案）识别，看速度与可读性"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import os
import time
import glob

BK = r'E:\jin\netclass\data\backup\q7_20261208_130846'
fs = sorted(glob.glob(os.path.join(BK, '*.png')))[:12]
print('样本', len(fs), '张')

t0 = time.time()
from rapidocr_onnxruntime import RapidOCR
eng = RapidOCR()
print('引擎加载 %.1fs' % (time.time() - t0))

for i, f in enumerate(fs, 1):
    t = time.time()
    try:
        res, elapse = eng(f)
    except Exception as e:
        print(i, 'ERR', e)
        continue
    txt = ' | '.join([r[1] for r in (res or [])])
    print('\n[%d] %s  %.2fs  %.0f×%.0f' % (i, os.path.basename(f), time.time() - t,
                                       0, 0))
    print('   OCR:', txt[:220].replace('\n', ' '))

# -*- coding: utf-8 -*-
import sys, time
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
t = time.time()
res, el = ocr(r'E:\jin\netclass\data\media\733397\p733397_001.png')
print('耗时 %.2fs' % (time.time() - t), 'elapse', el)
print(res)

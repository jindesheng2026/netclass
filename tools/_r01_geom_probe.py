# -*- coding: utf-8 -*-
u"""探针：看 PDF 里 A B C 与下坠 1 1 1 的字号/坐标，判断能否按几何贴回"""
import os, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import fitz
PDF = r'D:\资料库\01 教学资源\初中\九年级\数学\模拟卷\2023年广东省深圳市光明区春雷学校九年级下学期数学中考复习第一次模拟测试卷（原卷版）.pdf'
doc = fitz.open(PDF)
page = doc[0]
d = page.get_text('dict')
for bi, b in enumerate(d['blocks'][:6]):
    print(u'\n=== block %d  bbox=%s ===' % (bi, [round(v) for v in b['bbox']]))
    for li, l in enumerate(b['lines'][:14]):
        for s in l['spans']:
            print(u'  line%02d size=%.1f x=%.0f y=%.0f  %r' % (li, s['size'], s['bbox'][0], s['bbox'][1], s['text']))

# -*- coding: utf-8 -*-
"""查 docx 内嵌图原始尺寸，看 039 是不是本来就这么小"""
import sys, os, zipfile, io
import docx
from PIL import Image

P = r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市龙岗区联邦学校等两校2022-2023学年八年级上学期期中数学试卷 （原卷版）.docx'

z = zipfile.ZipFile(P)
media = [n for n in z.namelist() if n.startswith('word/media/')]
print('内嵌图数', len(media))

# 逐个找 90x90 左右的小图
cands = []
for n in media:
    b = z.read(n)
    try:
        im = Image.open(io.BytesIO(b))
        cands.append((n, im.size, len(b)))
    except Exception as e:
        cands.append((n, 'ERR', len(b)))
print('\n尺寸接近 90x90 的：')
for n, sz, sz_b in cands:
    if sz != 'ERR' and 60 <= sz[0] <= 130 and 60 <= sz[1] <= 130:
        print('  ', n, sz, sz_b // 1024, 'KB')

print('\nEMU 显示尺寸（docx 里 xml 的 cx/cy）：')
import re
xml = z.read('word/document.xml').decode('utf8', 'ignore')
for m in re.finditer(r'<wp:extent cx="(\d+)" cy="(\d+)"', xml):
    cx, cy = int(m.group(1)), int(m.group(2))
    print('   %.0f x %.0f px(96dpi)  = %.1f x %.1f cm' % (cx / 9525, cy / 9525, cx / 360000, cy / 360000))

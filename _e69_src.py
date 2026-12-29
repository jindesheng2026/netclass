# -*- coding: utf-8 -*-
"""D437 step2: 看原卷 docx 里第 12 张图的原始格式与尺寸"""
import zipfile
import os
from PIL import Image
import io

DOCX = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\18 平行四边形\18-平行四边形的判定-专题训练.docx"
print(os.path.exists(DOCX), DOCX)

with zipfile.ZipFile(DOCX) as z:
    names = [n for n in z.namelist() if n.startswith('word/media/')]
    def key(n):
        b = os.basename(n) if False else n.rsplit('/', 1)[-1]
        stem = b.split('.')[0]
        pre = ''.join(ch for ch in stem if ch.isalpha())
        num = ''.join(ch for ch in stem if ch.isdigit())
        return (pre, int(num) if num else 0)
    names.sort(key=key)
    print('共 %d 个媒体文件' % len(names))
    for i, n in enumerate(names[:40], 1):
        data = z.read(n)
        info = ''
        if n.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            try:
                im = Image.open(io.BytesIO(data))
                info = '%sx%s' % (im.width, im.height)
            except Exception as e:
                info = 'ERR %s' % e
        elif n.lower().endswith(('.emf', '.wmf')):
            info = 'VECTOR %d B' % len(data)
        print('  %2d  %-28s %8d B  %s' % (i, n.rsplit('/', 1)[-1], len(data), info))

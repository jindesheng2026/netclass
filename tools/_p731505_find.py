# -*- coding: utf-8 -*-
import pymupdf, re

PDF = r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\华师（数学）\【华师】七上数学一课一练-新版\3.2.2 由视图到立体图形（分层练习）.pdf'
doc = pymupdf.open(PDF)
KEY = '所得到的平面图形都相同'
for i, pg in enumerate(doc):
    t = pg.get_text()
    if KEY in t:
        print('第 %d 页命中' % (i + 1))
        idx = t.find(KEY)
        print(repr(t[max(0, idx - 300):idx + 200]))
        doc[i].get_pixmap(dpi=150).save(r'E:\jin\netclass\data\export\_p731505_hit.png')
        print('已出图 _p731505_hit.png，本页图片数', len(pg.get_images(full=True)))
        break
else:
    print('全卷没找到这句话（说明题干是串来的）')
    # 顺带把所有 「一个几何体」 出现的位置打出来
    for i, pg in enumerate(doc):
        t = pg.get_text()
        if '一个几何体' in t:
            print('第 %d 页含「一个几何体」' % (i + 1))

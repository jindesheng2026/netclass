# -*- coding: utf-8 -*-
import pymupdf
CASES=[(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2026中考数学二轮复习讲练测\【专题专练】01 数与式、方程与不等式.pdf', [u'解分式方程', u'3𝑥+6']),
       (r'D:\资料库\01 教学资源\初中\九年级\数学\中考真题\2022年广东省深圳市龙岗区金稻田学校中考数学试题（解析版）.pdf', [u'43x＝2021', u'均为实数']),
       (r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\冀教版\【冀教】八上数学单元检测-新版\第14章 实数（提升卷）.pdf', [u'聪聪', u'贝贝']),
       (r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf', [u'完全平方公式分解的个数', u'不能用完全平方']),
       (r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2022-2023学年深圳市南山实验教育集团8上期中数学试卷+答案.pdf', [u'立方根是', u'若'])]
for path,kws in CASES:
    print('#'*90); print(path[-40:])
    d=pymupdf.open(path)
    for i,pg in enumerate(d):
        t=pg.get_text()
        hit=any(k in t for k in kws[:1])
        if hit:
            print('=== page',i+1)
            # 打印命中行附近
            lines=t.split('\n')
            for j,ln in enumerate(lines):
                if any(k in ln for k in kws):
                    print('\n'.join(lines[max(0,j-2):j+14]))
                    print('---')
                    break
            break
    d.close()

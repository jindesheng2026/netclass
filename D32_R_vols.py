# -*- coding: utf-8 -*-
import os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import textkit
VOLS={
 735416:(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\19 一次函数\19-一次函数的图像与性质（1）-专题训练.docx',
         ['kb','k ＜ 0','k＜0','经过A','两点']),
 735756:(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题（16-20）】\专项19-一次函数的图像与性质（1）-专题训练.docx',
         ['kb','图象如图']),
 735430:(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\19 一次函数\19-正比例函数-专题训练.docx',
         ['P1','y1','正比例函数']),
 733668:(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023年中考数学（知识点＋真题练习）\2023中考数学必刷真题考点分类专练（34个专题）(1)\专题27 数据的分析（共50题）.docx',
         ['方差','S甲','射击']),
 733698:(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023年中考数学（知识点＋真题练习）\2023中考数学必刷真题考点分类专练（34个专题）\专题27 数据的分析（共50题）.docx',
         ['方差','S甲','射击']),
 733632:(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023年中考数学（知识点＋真题练习）\2023中考数学必刷真题考点分类专练（34个专题）(1)\专题03 分式（共44题）.docx',
         ['比较大小','2﹣2','3⁰','30']),
}
for rid,(p,keys) in VOLS.items():
    if not os.path.exists(p): print(rid,'PATH NF'); continue
    r=textkit.extract_docx(p); lines=list(r) if isinstance(r,list) else list(r[0])
    # 解析版分界
    cut=next((i for i,l in enumerate(lines) if '解析版' in str(l)),len(lines))
    print('='*25,rid,'cut',cut,'total',len(lines))
    for i,l in enumerate(lines):
        s=str(l)
        if any(k in s for k in keys):
            tag='学' if i<cut else '解'
            print('  [%s]%d %s'%(tag,i,repr(s.strip()[:90])))

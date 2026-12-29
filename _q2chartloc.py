# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

CASES = [
 (r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\湘教版\6.2 统计图（分层练习）.pdf',
  [u'课外兴趣小组', u'文艺小组活动次数'], 'q2138581'),
 (r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\冀教（数学）\【冀教】七上数学单元检测-新版\第1章 有理数（综合测试）.pdf',
  [u'车床', u'修复时间'], 'q1843501'),
]
for path, kws, name in CASES:
    print('=' * 100)
    print(os.path.basename(path), os.path.exists(path))
    doc = fitz.open(path)
    print('页数', len(doc))
    for kw in kws:
        print('  %s -> %s' % (kw, [i + 1 for i in range(len(doc)) if kw in doc[i].get_text()]))
    doc.close()

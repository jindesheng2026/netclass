# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'

# --- 2257184 裁 p2 / p15 / p16
P1 = r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\浙教版\2.1 有理数的加法（分层练习）.pdf'
doc = fitz.open(P1)
for pno in (1, 14, 15):
    pix = doc[pno].get_pixmap(dpi=220)
    fn = os.path.join(OUT, 'q2257184_p%d_20261214.png' % (pno + 1))
    pix.save(fn)
    print('2257184 p%d -> %s' % (pno + 1, os.path.basename(fn)))
print('  p15 文本:', doc[14].get_text().replace('\n', ' ')[:400])
doc.close()

# --- 1274362 找文件
D2 = r'D:\资料库\01 教学资源\初中\八年级\数学\同步练'
target = [f for f in os.listdir(D2) if f.startswith(u'第四章') and u'一次函数' in f and f.endswith('.pdf')]
print('\n1274362 候选:', target)
for f in target:
    fp = os.path.join(D2, f)
    if u'学生版' not in f:
        continue
    doc = fitz.open(fp)
    print('  %s 总页 %d' % (f, doc.page_count))
    for kw in [u'自变量', u'内蒙古']:
        hits = [i for i in range(doc.page_count) if kw in doc[i].get_text()]
        print('    「%s」 -> %s' % (kw, [h + 1 for h in hits]))
    # 找「函数」+「取值范围」
    for i in range(doc.page_count):
        t = doc[i].get_text()
        if u'自变量' in t and u'取值范围' in t and u'内蒙古' in t:
            pix = doc[i].get_pixmap(dpi=220)
            fn = os.path.join(OUT, 'q1274362_p%d_20261214.png' % (i + 1))
            pix.save(fn)
            print('    p%d -> %s' % (i + 1, os.path.basename(fn)))
            print('    文本:', t.replace('\n', ' ')[:500])
            break
    doc.close()

# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')

p = r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教版（上海试用本）\【上海54】八上数学一课一练\17.1 一元二次方程的概念 同步练习.docx'
try:
    import docx
except ImportError:
    print('no python-docx')
    sys.exit(0)
d = docx.Document(p)
print('段落数', len(d.paragraphs))
# 找含「月亮」的段落
for i, para in enumerate(d.paragraphs):
    t = para.text.strip()
    if u'月亮' in t:
        print('--- para %d ---' % i)
        print(t)
        for j in range(i + 1, min(i + 8, len(d.paragraphs))):
            print('  +%d: %s' % (j - i, d.paragraphs[j].text.strip()[:200]))
        print()

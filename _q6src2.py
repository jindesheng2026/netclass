# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz, zipfile
# 1878737 答案
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\苏科版\【苏科】七下数学期中专题复习-25春\【考点训练】期中真题必刷计算110题.pdf'
doc=fitz.open(p)
print('=== 1878737 找 15题答案 ===')
for pno in range(len(doc)):
    t=doc[pno].get_text()
    if u'5 3 2 2 21' in t or (u'周口' in t and u'答案' in t):
        i=t.find(u'周口')
        print('p%d:'%(pno+1), t[max(0,i-100):i+500].replace(chr(10),'~'))
        break
doc.close()
print()
print('=== 2102733 docx 22题题干 ===')
z=zipfile.ZipFile(r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期中\精品解析：广东省深圳市坪山区2023-2024学年七年级上学期期中数学试题（解析版）.docx')
xml=z.read('word/document.xml').decode('utf-8',errors='ignore')
txt=re.sub(u'<[^>]+>',u'',xml)
i=txt.find(u'22. 如图，A，B两点')
print('pos',i)
print(txt[max(0,i-300):i+600])

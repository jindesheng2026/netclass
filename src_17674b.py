# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\初中\九年级\数学\模拟卷\【2月 27校联考】2022年初三质量检测  数学试卷+解析答案.pdf'
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    n=t.count('故选')
    print(i,'len',len(t),'故选',n, 'head', t.strip()[:18].replace('\n',' '))
doc.close()

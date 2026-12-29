# -*- coding: utf-8 -*-
import docx
P2 = r'D:\资料库\01 教学资源\初中\八年级\数学\模拟卷\深圳卷02（教师版）.docx'
d = docx.Document(P2)
paras = [p.text.strip() for p in d.paragraphs]
for i in range(48, 64):
    if i < len(paras):
        print('[%d] %s' % (i, paras[i][:300]))

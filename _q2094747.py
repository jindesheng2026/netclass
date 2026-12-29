# -*- coding: utf-8 -*-
import docx
p=r'E:\jin\netclass\data\tmp_2094747.docx'
d=docx.Document(p)
print('段落数',len(d.paragraphs))
hit=0
for i,pa in enumerate(d.paragraphs):
    t=(pa.text or '').strip()
    if ('tanB' in t.replace(' ','')) or ('Rt△ABC' in t and 'a' in t) or ('∠B' in t and '°' in t):
        print('--- para',i)
        print(t[:400])
        hit+=1
        if hit>6: break

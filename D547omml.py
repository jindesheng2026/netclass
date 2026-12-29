# -*- coding: utf-8 -*-
import zipfile,re
p=r'D:\资料库\04 待归类\新增初中数学试卷\七上数学\北师（数学）\新七上数学期末复习专题（北师大）\专题02 有理数及其运算（易错必刷40题12种题型专项训练）（解析版）.docx'
z=zipfile.ZipFile(p)
xml=z.read('word/document.xml').decode('utf-8')
# 按段落切, 找含"32"和"9×"的段, 提取 m:t 和 w:t
paras=re.findall(r'<w:p[ >].*?</w:p>',xml,re.S)
print('段落',len(paras))
def texts(pa):
    return ''.join(re.findall(r'<(?:m:t|w:t)[^>]*>(.*?)</(?:m:t|w:t)>',pa,re.S))
for i,pa in enumerate(paras):
    t=texts(pa)
    if '32×' in t or '9×' in t or '36×' in t or '＝﹣1' in t or '＝33' in t:
        print(i,repr(t[:120]))
# media 列表
media=[n for n in z.namelist() if n.startswith('word/media/')]
print('media',len(media))

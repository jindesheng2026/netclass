# -*- coding: utf-8 -*-
import os, sys, zipfile, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\初中数学【专项练习题（1-4 ）】（数学）\01-绝对值-专题培优.docx'
print('exists',os.path.exists(p))
z=zipfile.ZipFile(p)
xml=z.read('word/document.xml').decode('utf-8',errors='ignore')
# 去标签按 w:t 拼文本，保留上标标记 vertAlign
import html
# 找含 2021 的段落
paras=re.findall(r'<w:p[ >].*?</w:p>',xml,re.S)
for i,para in enumerate(paras):
    if '2021' in para or '2020' in para:
        texts=re.findall(r'<w:t[^>]*>(.*?)</w:t>',para)
        vert=re.findall(r'vertAlign w:val="(\w+)"',para)
        print('--- para',i,'vert',vert)
        print(html.unescape(''.join(texts))[:200])

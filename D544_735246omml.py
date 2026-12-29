# -*- coding: utf-8 -*-
import os,sys,zipfile,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
src=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\08 二元一次方程组\08-三元一次方程组的解法-专题训练.docx'
z=zipfile.ZipFile(src)
xml=z.read('word/document.xml').decode('utf-8')
# 按 w:p 切段，提取每段内 m:t 与 w:t 文本
paras=re.findall(r'<w:p[ >].*?</w:p>',xml,re.S)
print('段落XML',len(paras))
def texts(p,tag):
    return re.findall(r'<'+tag+r'[^>]*>(.*?)</'+tag+r'>',p,re.S)
out=[]
for i,p in enumerate(paras):
    wt=texts(p,'w:t'); mt=texts(p,'m:t')
    if mt:
        joined=''.join(mt)
        if joined.strip():
            out.append(f'[P{i}] MATH(m:t)={"|".join(mt)}')
open(r'E:\jin\netclass\scratch\D544\735246_omml.txt','w',encoding='utf-8').write('\n'.join(out))
print('含oMath段',len(out),'写入')

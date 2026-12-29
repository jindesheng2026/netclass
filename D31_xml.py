# -*- coding: utf-8 -*-
import os, sys, zipfile, re, bisect
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\北师大版\【北师】九上数学专题复习\第2章 一元二次方程（3类知识拓展）.docx'
z=zipfile.ZipFile(p)
xml=z.read('word/document.xml').decode('utf-8')
i=132464
ps=[m.start() for m in re.finditer(r'<w:p\b',xml)]
pi=bisect.bisect_right(ps,i)-1; pe=xml.find('</w:p>',i)
para=xml[ps[pi]:pe]
om=re.search(r'<m:oMath\b.*?</m:oMath>',para,re.S).group(0)
# 逐层展开：标签 + 文本
def walk(s,depth=0):
    for m in re.finditer(r'<(/?)(m:\w+)(?:\s[^>]*)?>|<m:t[^>]*>(.*?)</m:t>',s):
        if m.group(3) is not None:
            print('  '*depth+'TXT '+repr(m.group(3)))
        elif m.group(1)=='/':
            depth-=1
        else:
            print('  '*depth+'<'+m.group(2)+'>')
            depth+=1
walk(om)
z.close()

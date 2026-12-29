# -*- coding: utf-8 -*-
import zipfile, os, re, sys
src=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\鲁教版（五四制）\【鲁教54】八上数学一课一练\4.2.1 旋转的定义与性质 同步练习.docx"
z=zipfile.ZipFile(src)
doc=z.read("word/document.xml").decode("utf-8","ignore")
paras=re.split(r'</w:p>',doc)
out=[]
for p in paras:
    ts=re.findall(r'<w:t[^>]*>(.*?)</w:t>',p)
    t="".join(ts)
    t=re.sub(r'<[^>]+>','',t)
    if t.strip(): out.append(t.strip())
print("段落数:",len(out))
for i,t in enumerate(out):
    print(f"[{i}] {t[:120]}")

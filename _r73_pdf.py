# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import fitz
src=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\北京版\【北京】八上数学一课一练-新版\12.9 逆命题、逆定理（分层练习）.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for pi,page in enumerate(doc):
    t=page.get_text()
    if "逆定理" in t and ("三个定理" in t or "存在逆定理" in t):
        print("="*20,"page",pi)
        print(t)
doc.close()

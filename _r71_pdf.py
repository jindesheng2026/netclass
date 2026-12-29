# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import pdfplumber
src=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\湘教版\【湘教】八上数学一课一练-新版\2.4 整数指数幂（分层练习）.pdf"
print("exists:",os.path.exists(src))
with pdfplumber.open(src) as pdf:
    print("pages:",len(pdf.pages))
    for i,page in enumerate(pdf.pages):
        t=page.extract_text() or ""
        if "x + y" in t or "9" in t and "x-2y" in t or "2m" in t:
            print("="*25,"page",i+1)
            print(t)

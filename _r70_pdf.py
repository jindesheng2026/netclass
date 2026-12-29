# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import pdfplumber
src=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教（五四制）\【沪教54】八上数学一课一练-新版\19.2.6 科学记数法（分层练习）.pdf"
print("exists:",os.path.exists(src))
with pdfplumber.open(src) as pdf:
    print("pages:",len(pdf.pages))
    for i,page in enumerate(pdf.pages):
        t=page.extract_text() or ""
        if "传播速度" in t or "108" in t or "3×10" in t:
            print("="*30,"page",i+1)
            print(t)

# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import pdfplumber
src=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\八上数学第一次月考试卷-25秋\【华师】8上数学第1次月考【第10~11章】.pdf"
print("exists:",os.path.exists(src))
with pdfplumber.open(src) as pdf:
    print("pages:",len(pdf.pages))
    for i,page in enumerate(pdf.pages):
        t=page.extract_text() or ""
        if "0.21" in t or "44100" in t or "0.0441" in t:
            print("="*30,"page",i+1)
            print(t)

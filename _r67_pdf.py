# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import pdfplumber
src=r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期中\【数学】2020年深圳市南山区2019-2020学年七年级下学期期中数学试题（解析版）_removed.pdf"
print("exists:",os.path.exists(src))
with pdfplumber.open(src) as pdf:
    print("pages:",len(pdf.pages))
    for i,page in enumerate(pdf.pages):
        t=page.extract_text() or ""
        if "2018" in t or "2019" in t or "3.14" in t:
            print("="*30,"page",i+1)
            print(t)

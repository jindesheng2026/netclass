# -*- coding: utf-8 -*-
import pdfplumber, os, sys, re
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\翼教版-新版\【翼教】八下数学一课一练-新版\20.4一次函数的应用（分层练习）.pdf"
print("exists:", os.path.exists(p))
with pdfplumber.open(p) as pdf:
    print("pages:", len(pdf.pages))
    for i,pg in enumerate(pdf.pages):
        t=pg.extract_text() or ""
        if ("面积相等" in t) or ("道具" in t) or ("P" in t and "直线" in t):
            print(f"\n===== p{i+1} =====")
            print(t)

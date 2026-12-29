# -*- coding: utf-8 -*-
import os, pdfplumber, re
path = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\湘教版\【湘教】八上数学一课一练-新版\2.5.2 分式方程的应用（分层练习）.pdf"
print("存在:", os.path.exists(path))
if not os.path.exists(path):
    raise SystemExit
with pdfplumber.open(path) as pdf:
    print("总页数:", len(pdf.pages))
    for i, page in enumerate(pdf.pages):
        t = page.extract_text() or ""
        if "节能灯" in t or "650" in t:
            print(f"\n===== 第 {i+1} 页 =====")
            print(t)

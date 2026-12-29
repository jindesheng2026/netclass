# -*- coding: utf-8 -*-
import pymupdf
p = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\苏科版\【苏科】八上数学一课一练-新版\2.3.1 无理数（分层练习）.pdf"
doc = pymupdf.open(p)
for i in range(doc.page_count):
    t = doc[i].get_text()
    if "最小的是" in t and "下列实数" in t:
        print("=== page", i + 1)
        for ln in t.split(chr(10)):
            if ln.strip():
                print("   ", repr(ln[:110]))
        print("--- 原始字符码位 ---")
        for ln in t.split(chr(10)):
            if "下列实数" in ln:
                print([hex(ord(ch)) for ch in ln[:40]])
                print(repr(ln[:40]))

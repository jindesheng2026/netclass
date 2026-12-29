# -*- coding: utf-8 -*-
"""看原 PDF 里这道题的真实构成：文本层 / 公式是否图片 / 分式是否拆行
定位：在 PDF 里搜「倍值函数」
"""
import os, sys, json
os.chdir(r"E:\jin\netclass")
PDF = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习讲练测（一）\重难点05 涉及二次函数的图形变化类问题，与二次函数有关的创新类问题.pdf"
import fitz
doc = fitz.open(PDF)
print("页数", doc.page_count)
for i, page in enumerate(doc):
    t = page.get_text()
    if "倍值函数" in t:
        print("=== 第 %d 页 (0基) 命中 ===" % i)
        lines = t.split("\n")
        for ln in lines[:70]:
            print(repr(ln))
        print("--- 该页图片数", len(page.get_images(full=True)), "绘图对象", len(page.get_drawings()))
        break

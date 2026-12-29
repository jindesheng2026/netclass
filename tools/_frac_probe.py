# -*- coding: utf-8 -*-
"""试点：用 PDF 坐标把「拆行分式」重建
第 10 页第 22 题范围内，打印每个 span 的 bbox+文本，验证上下分式判定
"""
import os, re, json
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
PDF = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习讲练测（一）\重难点05 涉及二次函数的图形变化类问题，与二次函数有关的创新类问题.pdf"
doc = fitz.open(PDF)
page = doc[10]
d = page.get_text("dict")
spans = []
for b in d["blocks"]:
    if b["type"] != 0:
        continue
    for l in b["lines"]:
        for s in l["spans"]:
            t = s["text"]
            if not t.strip():
                continue
            spans.append({"x0": s["bbox"][0], "y0": s["bbox"][1], "x1": s["bbox"][2], "y1": s["bbox"][3],
                          "size": round(s["size"], 2), "t": t})
spans.sort(key=lambda z: (round(z["y0"], 1), z["x0"]))
print("span 总数", len(spans))
# 只打 22 题附近（从含「22．」到含「芒果老师」）
started = False
for s in spans:
    if "22．" in s["t"] or "倍值函数" in s["t"]:
        started = True
    if started:
        print("y%7.1f x%6.1f~%6.1f sz%-5.1f | %r" % (s["y0"], s["x0"], s["x1"], s["size"], s["t"]))
    if started and "芒果老师" in s["t"]:
        break

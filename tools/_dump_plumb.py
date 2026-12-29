# -*- coding: utf-8 -*-
import pdfplumber
p = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\浙教版\【浙教】八上数学一课一练-新版\3.1 认识不等式（分层练习）.pdf"
with pdfplumber.open(p) as pdf:
    pg = pdf.pages[7]
    rows = pg.extract_text_lines(x_tolerance=2, y_tolerance=3)
    for r in rows:
        t = r["text"]
        if r["top"] < 200:
            print("top=%6.2f bot=%6.2f x=%6.2f-%6.2f | %s" % (r["top"], r["bottom"], r["x0"], r["x1"], t[:95]))
    print("=== 字符级：看 A B C 的实际坐标 ===")
    for c in pg.chars:
        if c["text"] in "ABC、" and 40 < c["top"] < 200:
            print("  %r top=%.2f bot=%.2f x0=%.2f x1=%.2f size=%.1f" % (c["text"], c["top"], c["bottom"], c["x0"], c["x1"], c.get("size", 0)))

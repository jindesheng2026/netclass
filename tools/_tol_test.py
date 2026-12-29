# -*- coding: utf-8 -*-
import pdfplumber
p = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\浙教版\【浙教】八上数学一课一练-新版\3.1 认识不等式（分层练习）.pdf"
with pdfplumber.open(p) as pdf:
    pg = pdf.pages[7]
    for tol in (4, 5, 6):
        rows = pg.extract_text_lines(x_tolerance=2, y_tolerance=tol)
        print("======== y_tolerance =", tol, " 行数", len(rows))
        for r in rows:
            if r["top"] < 200:
                print("   %6.2f | %s" % (r["top"], r["text"][:78]))

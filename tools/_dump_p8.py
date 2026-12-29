# -*- coding: utf-8 -*-
import fitz
p = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\浙教版\【浙教】八上数学一课一练-新版\3.1 认识不等式（分层练习）.pdf"
doc = fitz.open(p)
pg = doc[7]
print("page size", pg.rect)
d = pg.get_text("dict")
i = 0
for b in d["blocks"]:
    if b["type"] != 0: 
        print("[IMG block]", [round(v,1) for v in b["bbox"]]); continue
    for ln in b["lines"]:
        txt = "".join(s["text"] for s in ln["spans"])
        if not txt.strip(): continue
        i += 1
        print("%2d y=%6.1f x=%6.1f-%6.1f sz=%4.1f | %s" % (i, ln["bbox"][1], ln["bbox"][0], ln["bbox"][2], ln["spans"][0]["size"], txt[:90]))

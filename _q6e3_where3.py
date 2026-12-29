# -*- coding: utf-8 -*-
import os
import pymupdf as fitz
doc = fitz.open(r"E:\jin\netclass\data\export\_q2114407.pdf")
print("页数:", doc.page_count)
for pi in range(doc.page_count):
    txt = doc[pi].get_text()
    if u"线段AB的中点" in txt or u"CD=AC" in txt:
        print("p%d 命中" % (pi + 1))
OUT = r"E:\jin\netclass\data\export"
for pno in range(1, min(4, doc.page_count) + 1):
    pix = doc[pno - 1].get_pixmap(dpi=180)
    fn = os.path.join(OUT, "q2114407_p%d_20261214.png" % pno)
    pix.save(fn)
    print("→", fn)
doc.close()

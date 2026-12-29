# -*- coding: utf-8 -*-
import os
import pymupdf as fitz
doc = fitz.open(r"E:\jin\netclass\data\export\_q2114407.pdf")
OUT = r"E:\jin\netclass\data\export"
for pno in range(5, doc.page_count + 1):
    pix = doc[pno - 1].get_pixmap(dpi=180)
    fn = os.path.join(OUT, "q2114407_p%d_20261214.png" % pno)
    pix.save(fn)
    print("→", fn)
    txt = doc[pno - 1].get_text()
    if u"4." in txt and (u"CD" in txt or u"答案" in txt):
        print("   含CD/答案")
doc.close()

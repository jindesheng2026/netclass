# -*- coding: utf-8 -*-
import fitz
doc=fitz.open(r"E:\jin\netclass\data\export\_r87_doc.pdf")
print("pages",doc.page_count)
for i in range(doc.page_count):
    pix=doc[i].get_pixmap(dpi=170); pix.save(rf"E:\jin\netclass\data\export\_r87_doc_p{i+1}.png")
doc.close()
print("done")

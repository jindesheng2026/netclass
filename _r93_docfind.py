# -*- coding: utf-8 -*-
import fitz, sys
doc=fitz.open(r"E:\jin\netclass\data\export\_r93_740066.pdf")
print("pages",len(doc))
for i in range(len(doc)):
    t=doc[i].get_text().replace("\n"," ")
    if any(k in t for k in ["4x","3x","x²","x2","化简","求值"]):
        print("="*20,"p%d"%i)
        print(t[:300])

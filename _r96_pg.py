# -*- coding: utf-8 -*-
import fitz, os, sys
ROOT=r"E:\jin\netclass"; PDF=sys.argv[1]; PAGES=sys.argv[2].split(","); TAG=sys.argv[3]
doc=fitz.open(PDF)
for ps in PAGES:
    p=int(ps)-1
    pix=doc[p].get_pixmap(matrix=fitz.Matrix(2,2))
    out=os.path.join(ROOT,"data","export",f"_r96_{TAG}_p{p+1}.png")
    pix.save(out); print("saved",out)
doc.close()

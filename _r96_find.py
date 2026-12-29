# -*- coding: utf-8 -*-
import fitz, os, sys
ROOT=r"E:\jin\netclass"
PDF=sys.argv[1]; SEQ=int(sys.argv[2]); TAG=sys.argv[3]
doc=fitz.open(PDF)
print("pages",doc.page_count)
hit=[]
for i,pg in enumerate(doc):
    t=pg.get_text()
    for line in t.splitlines():
        ls=line.strip()
        if ls.startswith(f"{SEQ}.") or ls.startswith(f"{SEQ}、"):
            hit.append((i+1,ls[:30])); break
print("seq",SEQ,"hits",hit[:6])
if hit:
    p=hit[0][0]-1
    pix=doc[p].get_pixmap(matrix=fitz.Matrix(2,2))
    out=os.path.join(ROOT,"data","export",f"_r96_{TAG}_p{p+1}.png")
    pix.save(out); print("saved",out)
doc.close()

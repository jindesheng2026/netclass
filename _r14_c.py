import pymupdf as fitz, os
d=fitz.open(r"E:\jin\netclass\data\tmp_739072.pdf")
OUT=r"E:\jin\netclass\data\export"
for p in (8,24,25):
    if p-1 < len(d):
        d[p-1].get_pixmap(dpi=170).save(os.path.join(OUT,"q2100421_p%d_20261214.png"%p))
print("ok")

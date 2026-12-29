import pymupdf as fitz
d=fitz.open(r"E:\jin\netclass\data\tmp_739072.pdf")
d[8].get_pixmap(dpi=170).save(r"E:\jin\netclass\data\export\q2100421_p9_20261214.png")
print("ok")

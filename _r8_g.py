import pymupdf as fitz
doc=fitz.open(r"E:\jin\netclass\data\tmp_742217.pdf")
o1=r"E:\jin\netclass\data\export\q2101929_p8b_20261214.png"
doc[7].get_pixmap(clip=fitz.Rect(40,700,565.3,841.9), dpi=200).save(o1); print(o1)
o2=r"E:\jin\netclass\data\export\q2101929_p9_20261214.png"
doc[8].get_pixmap(clip=fitz.Rect(40,50,565.3,420), dpi=200).save(o2); print(o2)
doc.close()

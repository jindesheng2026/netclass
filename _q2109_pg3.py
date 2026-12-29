import pymupdf as fitz
P1 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\2022-2023学年深圳市南山区7下期末数学试卷及答案.pdf"
doc = fitz.open(P1)
pix = doc[21].get_pixmap(dpi=170)
pix.save(r"E:\jin\netclass\data\export\q2109740_p22_20261214.png")
print(pix.width, pix.height)
doc.close()

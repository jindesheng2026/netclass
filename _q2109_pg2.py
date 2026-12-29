import pymupdf as fitz, os
P2 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\广东省深圳市福田区2021-2022学年七年级下学期期末数学试题（解析版）.pdf"
doc = fitz.open(P2)
for pno in (7, 8):
    pix = doc[pno - 1].get_pixmap(dpi=170)
    fn = r"E:\jin\netclass\data\export\q2145111_p%d_20261214.png" % pno
    pix.save(fn); print(pno, pix.width, pix.height)
doc.close()

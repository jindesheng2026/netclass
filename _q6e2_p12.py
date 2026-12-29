import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db, pymupdf as fitz
OUT = r"E:\jin\netclass\data\export"
p = r"D:\资料库\01 教学资源\初中\七年级\数学\同步练\冀教版\6.3 二元一次方程组的应用（分层练习）.pdf"
doc = fitz.open(p)
for i in (11, 12):
    pg = doc[i]
    pix = pg.get_pixmap(dpi=170)
    fn = os.path.join(OUT, "q2133733_pg%d_20261214.png" % (i + 1))
    pix.save(fn)
    print(fn)
doc.close()

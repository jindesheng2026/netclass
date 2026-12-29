import os, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db")
p = c.execute("SELECT path FROM resources WHERE id=16892").fetchone()[0]
print(p, os.path.exists(p))
doc = fitz.open(p)
print("页数", doc.page_count)
doc[11].get_pixmap(dpi=170).save(r"E:\jin\netclass\data\export\_q1257286_p12.png")
print("已出图 p12")

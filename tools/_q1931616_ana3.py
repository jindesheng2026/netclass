import os, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db")
p = c.execute("SELECT path FROM resources WHERE id=736948").fetchone()[0]
doc = fitz.open(p)
pix = doc[16].get_pixmap(dpi=170)
pix.save(r"E:\jin\netclass\data\export\_q1931616_ana2.png")
print(pix.width, pix.height)

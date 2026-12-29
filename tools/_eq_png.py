import sqlite3, fitz
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
p = c.execute("SELECT path FROM resources WHERE id=8001").fetchone()[0]
doc = fitz.open(p)
for i in (1, 2):
    pg = doc[i]
    pix = pg.get_pixmap(dpi=170)
    out = r"E:\jin\netclass\data\export\_8001_p%d.png" % (i+1)
    pix.save(out)
    print(out, pix.width, "x", pix.height)
doc.close()

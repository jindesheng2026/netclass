import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db")
p = c.execute("SELECT path FROM resources WHERE id=736948").fetchone()[0]
doc = fitz.open(p)
pg = doc[2]
pix = pg.get_pixmap(dpi=170)
out = r"E:\jin\netclass\data\export\_q1931616_p3.png"
pix.save(out)
print(out, pix.width, pix.height)
for b in pg.get_text("dict")["blocks"]:
    if b["type"]!=0: continue
    for l in b["lines"]:
        t = "".join(s["text"] for s in l["spans"]).strip()
        if t: print("y=%.0f" % l["bbox"][1], "|", t[:80], "|", ",".join(sorted({s["font"] for s in l["spans"]})))

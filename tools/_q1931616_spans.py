import os, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db")
p = c.execute("SELECT path FROM resources WHERE id=736948").fetchone()[0]
doc = fitz.open(p)
pg = doc[2]
for b in pg.get_text("dict")["blocks"]:
    if b["type"]!=0: continue
    for l in b["lines"]:
        bb = l["bbox"]
        if not (150 < bb[1] < 200): continue
        for s in l["spans"]:
            if s["text"].strip():
                print("x=%.0f y=%.0f sz=%.1f [%s] %r" % (s["bbox"][0], s["bbox"][1], s["size"], s["font"][:22], s["text"]))

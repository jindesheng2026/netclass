import os, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db")
p = c.execute("SELECT path FROM resources WHERE id=736355").fetchone()[0]
doc = fitz.open(p)
doc[10].get_pixmap(dpi=170).save(r"E:\jin\netclass\data\export\_q1918958_p11.png")
for i in range(30, doc.page_count):
    t = doc[i].get_text().replace(" ","")
    if "蓄电池" in t:
        print("解析页", i+1)
        doc[i].get_pixmap(dpi=170).save(r"E:\jin\netclass\data\export\_q1918958_ana.png")
        break

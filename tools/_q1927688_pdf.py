import os, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db")
p = c.execute("SELECT path FROM resources WHERE id=736792").fetchone()[0]
doc = fitz.open(p)
print("页数", doc.page_count)
for i in range(min(6, doc.page_count)):
    t = doc[i].get_text().replace(" ","")
    if "压强" in t or "受力面积" in t:
        print("命中页", i+1)
        doc[i].get_pixmap(dpi=170).save(r"E:\jin\netclass\data\export\_q1927688_p%d.png" % (i+1))

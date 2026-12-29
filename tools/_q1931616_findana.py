import os, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db")
p = c.execute("SELECT path FROM resources WHERE id=736948").fetchone()[0]
doc = fitz.open(p)
print("总页", doc.page_count)
for i, pg in enumerate(doc):
    t = pg.get_text()
    if "反比例函数" in t and ("S" in t):
        if "6" in t and ("图象" in t):
            pass
    if "面积是定值" in t or "S₁" in t or ("反比例函数" in t and "图象上" in t):
        print("页", i + 1, "命中:", t.count("反比例函数"), "| 含'面积是':", "面积是定值" in t)
for i in range(20, doc.page_count):
    t = doc[i].get_text()
    if "面积是定值" in t:
        print("解析在页", i + 1)
        pix = doc[i].get_pixmap(dpi=170)
        pix.save(r"E:\jin\netclass\data\export\_q1931616_ana.png")
        print("已存图", pix.width, pix.height)
        break

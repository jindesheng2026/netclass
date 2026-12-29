import os, sys, collections
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import pdfplumber, textkit
p = r"E:\jin\netclass\data\papers\736727.pdf"
import sqlite3
c = sqlite3.connect(r"data/app.db")
path = c.execute("SELECT path FROM resources WHERE id=736727").fetchone()[0]
print("path", path)
with pdfplumber.open(path) as pdf:
    pg = pdf.pages[2]
    st = collections.Counter()
    for ch in pg.chars:
        if ch["text"] in ("¹","£","≠","≤"):
            st[(ch["text"], ch["fontname"])] += 1
    print("第3页:", st.most_common(10))
    print("map:", textkit._page_sym_map(pg))

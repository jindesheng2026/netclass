import re, sqlite3, fitz
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
p = c.execute("SELECT path FROM resources WHERE id=732698").fetchone()[0]
doc = fitz.open(p)
for i in (3, 4):
    print("=== p%d ===" % (i))
    print(re.sub(r"\s+", " ", doc[i].get_text())[:900])
doc.close()

import re, sqlite3, fitz
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
p = c.execute("SELECT path FROM resources WHERE id=732698").fetchone()[0]
doc = fitz.open(p)
for i in range(0, 3):
    t = re.sub(r"\s+", " ", doc[i].get_text())
    print("=== p%d tail ===\n%s\n" % (i+1, t[-420:]))
doc.close()

import re, sqlite3, fitz
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
p = c.execute("SELECT path FROM resources WHERE id=732698").fetchone()[0]
doc = fitz.open(p)
for kw in ["求a", "a+b", "唯一", "写出另一个"]:
    for i in range(len(doc)):
        t = doc[i].get_text()
        j = t.find(kw)
        if j >= 0:
            print("[p%d] kw=%s\n%s\n" % (i+1, kw, re.sub(r"\s+", " ", t[max(0,j-260):j+420])[:640]))
            break
doc.close()

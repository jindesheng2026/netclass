import sys; sys.stderr=open("nul","w")
import fitz,sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
p=c.execute("select path from resources where id=731120").fetchone()[0]
d=fitz.open(p)
for pg in (2,11):
    d[pg].get_pixmap(dpi=170).save(r"E:\jin\netclass\data\export\_p731120_%d.png"%(pg+1))
print("ok")

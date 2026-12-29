import sys; sys.stderr=open("nul","w")
import fitz,sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
p=c.execute("select path from resources where id=737858").fetchone()[0]
d=fitz.open(p); print("页数",d.page_count)
for i in range(2):
    d[i].get_pixmap(dpi=190).save(r"E:\jin\netclass\data\export\_p737858_%d.png"%(i+1))
print("ok")

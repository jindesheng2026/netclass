import sys,re; sys.stderr=open("nul","w")
import fitz,sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
p=c.execute("select path from resources where id=731120").fetchone()[0]
d=fitz.open(p)
for i in range(d.page_count):
    t=d[i].get_text("text")
    if "计算" in t:
        print("=== 页%d ==="%(i+1))
        j=t.find("计算")
        print(t[max(0,j-80):j+700])

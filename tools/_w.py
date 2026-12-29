import sys,re; sys.stderr=open("nul","w")
import fitz,sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
p=c.execute("select path from resources where id=731120").fetchone()[0]
d=fitz.open(p)
for i in range(d.page_count):
    t=d[i].get_text("text")
    if "计算" in t and "-24" in t.replace(" ",""):
        print("=== 页%d ==="%(i+1)); print(t[:1800]); break

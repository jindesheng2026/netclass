import sys,re
sys.stderr=open("nul","w")
import fitz,sqlite3,difflib
CN=re.compile(r"[\u4e00-\u9fa5]")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
p=c.execute("select path from resources where id=737721").fetchone()[0]
d=fitz.open(p)
pg=re.sub(r"\s+","",d[0].get_text("text"))
s=c.execute("select stem from questions where id=1948365").fetchone()[0]
a=re.sub(r"\s+","",s)
key="".join(ch for ch in a if CN.match(ch) or ch.isdigit())[:24]
print("key=",key,"len",len(key))
m=difflib.SequenceMatcher(None,key,pg,autojunk=False)
r=m.find_longest_match(0,len(key),0,len(pg))
print("match size",r.size,"b",r.b)
print("pg样本",pg[:80])

import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
n=0
for qid,stem in c.execute("select id,stem from questions where pickable=1"):
    s=re.sub(r"\s+","",stem or "")
    if re.search(r"\d\s*o(?![a-zA-Z])",stem or "") and ("角" in s or "∠" in s):
        m=re.search(r".{0,18}\d\s*o.{0,12}", stem)
        print(qid, "|", (m.group(0) if m else "")[:50].replace("\n"," "))
        n+=1
        if n>=12: break

import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
RE = re.compile(r"^[A-Ha-h]{1,6}[。\.、,，]?\s*$")
ONE = re.compile(r"^[A-H]$")
n=0; samples=[]
for qid, ans, qt in c.execute("select id,answer,qtype from questions where pickable=1 and answer is not null and length(answer)<=10"):
    a=(ans or "").strip()
    if RE.match(a) and not ONE.match(a):
        n+=1
        if len(samples)<10: samples.append((qid,repr(ans),qt))
print("仍命中 A2 正则且非单字母:", n)
for s in samples: print("  ", s)

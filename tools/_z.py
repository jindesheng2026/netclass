import sys,re; sys.stderr=open("nul","w")
import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
FF=chr(0xFFFD)
r=c.execute("select name,path,question_count,answer_count from resources where id=731120").fetchone()
print("卷",r[0],"| 题",r[2],"答",r[3])
for x in c.execute("select id,seq,qtype,stem,answer,pickable,cond_reason from questions where resource_id=731120 order by seq"):
    s=x[3] or ""; mark=""
    if FF in s: mark+="FFFD%d "%s.count(FF)
    if "°" in s: mark+="°%d "%s.count("°")
    print("#%s s%s %s [%s] pk=%s %s"%(x[0],x[1],x[2],mark.strip(),x[5],(x[6] or "")[:24]))
    print("   ",re.sub(r"\s+"," ",s)[:110])

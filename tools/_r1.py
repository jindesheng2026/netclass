import sys,re; sys.stderr=open("nul","w")
import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
FF=chr(0xFFFD)
r=c.execute("select name,path,subject,stage,grade,question_count,answer_count,parse_msg from resources where id=737858").fetchone()
print("卷",r[0]); print("path",r[1]); print(r[2],r[3],r[4],"题",r[5],"答",r[6]); print("msg",(r[7] or "")[:100])
print("---")
for x in c.execute("select id,seq,qtype,stem,pickable,cond_reason from questions where resource_id=737858 order by seq"):
    s=x[3] or ""
    print("#%s s%s %s pk=%s [%s] %s"%(x[0],x[1],x[2],x[4],(x[5] or "")[:20],re.sub(r"\s+"," ",s)[:90]))

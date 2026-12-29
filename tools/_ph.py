import sys,re; sys.stderr=open("nul","w")
import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
r=c.execute("""select q.id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,q.kp,q.cond_reason,
 r.id,r.name,r.subject,r.stage,r.grade,r.path,r.category
 from questions q join resources r on r.id=q.resource_id where q.id=1815921""").fetchone()
if not r: print("无此题"); raise SystemExit
print("题#%s seq%s %s pick=%s"%(r[0],r[1],r[2],r[7]))
print("卷 %s | %s | %s %s %s"%(r[10],r[11],r[12],r[13],r[14]))
print("category",r[16],"kp",r[8],"reason",r[9])
print("path",r[15])
print("--- 题干"); print(r[3])
print("--- 选项"); print(r[4])
print("--- 答案"); print(r[5])
print("--- 解析"); print((r[6] or "")[:600])

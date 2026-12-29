import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
r=c.execute("select name,question_count,answer_count,quality,parse_status,path from resources where id=737843").fetchone()
print("卷737843:", r[0][:60], "| 题", r[1], "| 答案", r[2], "| q=", r[3], "|", r[4])
rows=list(c.execute("select id,seq,qtype,stem,answer,has_answer from questions where resource_id=737843 order by seq"))
print("实际题数", len(rows))
bad=[x for x in rows if ('二次根式' in (x[3] or '') or '根号' in (x[3] or '') or '化简' in (x[3] or '')) and '√' not in (x[3] or '') and '【IMG:' not in (x[3] or '') and '【FIG:' not in (x[3] or '')]
print("疑似根号丢失", len(bad))
withans=sum(1 for x in rows if x[5])
print("有答案", withans)
for x in rows[:6]:
    print(" #%d seq=%s %s | %r | ans=%r" % (x[0],x[1],x[2],(x[3] or '')[:70],(x[4] or '')[:20]))

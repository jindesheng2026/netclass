import sqlite3,re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
rows=cur.execute("select id,resource_id,stem from questions where instr(stem,char(0xE003))>0 or instr(stem,char(0xE004))>0 limit 6").fetchall()
print('=== E003/E004 上下文')
for qid,rid,s in rows:
    i=max(s.find('\ue003'),s.find('\ue004'))
    seg=s[max(0,i-50):i+50]
    print('#%s 卷%s | %s' % (qid,rid,seg.replace('\n','⏎')))
print('=== E5E5 / E009 / E010')
for code in (0xE5E5,0xE009,0xE010):
    r=cur.execute("select id,resource_id,stem from questions where instr(stem,char(?))>0 limit 2",(code,)).fetchall()
    for qid,rid,s in r:
        i=s.find(chr(code)); print('U+%04X #%s 卷%s | %s' % (code,qid,rid,s[max(0,i-40):i+40].replace('\n','⏎')))

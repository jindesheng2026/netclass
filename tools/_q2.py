import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
r=dict(c.execute("select * from resources where id=734522").fetchone())
for k in ('id','name','path','subject','grade','stage','category','is_exam','parse_status','question_count','answer_count','quality'):
    print(k,'=',r[k])
print()
print("本卷题数/池内:", c.execute("select count(*),sum(pickable) from questions where resource_id=734522").fetchone())
for x in c.execute("select id,seq,qtype,pickable,substr(stem,1,45) s,length(stem) L from questions where resource_id=734522 order by seq"):
    print(" #%d seq=%s %s pick=%s L=%d | %s"%(x['id'],x['seq'],x['qtype'],x['pickable'],x['L'],x['s'].replace(chr(10),' ')))

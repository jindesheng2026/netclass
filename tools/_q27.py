import sqlite3,json
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
r=dict(c.execute("select * from questions where id=1235314").fetchone())
for k in ('id','resource_id','seq','qtype','pickable','has_answer','opts_bad'):
    print(k,'=',r.get(k))
print('--- stem ---'); print(r['stem'])
print('--- options ---'); print(r['options'])
print('--- answer ---'); print(r['answer'])
print('--- analysis ---'); print(r['analysis'])
rs=dict(c.execute("select id,name,subject,grade,text_len,question_count from resources where id=?",(r['resource_id'],)).fetchone())
print(rs)

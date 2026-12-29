import sqlite3,json,os
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
r=dict(c.execute("select * from questions where id=1287846").fetchone())
for k in ('id','resource_id','seq','qtype','pickable','has_answer'):
    print(k,'=',r[k])
print('--- stem ---'); print(r['stem'])
print('--- options ---'); print(r['options'])
print('--- answer ---'); print(r['answer'])
print('--- analysis ---'); print((r['analysis'] or '')[:700])
print('--- images ---'); print(r['images'])
rs=dict(c.execute("select id,name,subject,grade from resources where id=?",(r['resource_id'],)).fetchone())
print(rs)

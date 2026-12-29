import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
r=dict(c.execute("select * from questions where id=1894178").fetchone())
for k in ('id','resource_id','seq','qtype','pickable','has_answer','opts_bad'):
    print(k,'=',r[k])
print('--- stem ---'); print(r['stem'])
print('--- options ---'); print(r['options'])
print('--- answer ---'); print(r['answer'])
print('--- analysis ---'); print((r['analysis'] or '')[:600])
print('--- images ---'); print(r['images'])

import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
r=dict(c.execute("select * from questions where id=1295954").fetchone())
for k in ('id','resource_id','seq','qtype','pickable','has_answer','opts_bad','points','score'):
    print(k,'=',r[k])
print('--- stem ---'); print(r['stem'])
print('--- options ---'); print(r['options'])
print('--- answer ---'); print(r['answer'])
print('--- analysis ---'); print((r['analysis'] or '')[:300])
print('--- images ---'); print(r['images'])
print()
rs=dict(c.execute("select * from resources where id=?",(r['resource_id'],)).fetchone())
for k in ('id','name','subject','grade','parse_status','question_count','answer_count','text_len'):
    print(k,'=',rs[k])

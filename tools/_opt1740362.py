import sqlite3, json
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
r=con.execute("select id,resource_id,seq,qtype,stem,options,answer,analysis from questions where id=1740362").fetchone()
print("rid",r["resource_id"],"seq",r["seq"],"qtype",r["qtype"])
print("ANS:",repr(r["answer"])[:300])
print("OPTS raw repr:")
for k,v in (json.loads(r["options"]) or {}).items():
    print(" ",k,repr(v))

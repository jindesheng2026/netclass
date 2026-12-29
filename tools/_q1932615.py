import sqlite3, json
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
r=con.execute("select id,resource_id,seq,qtype,stem,options,answer,analysis from questions where id=1932615").fetchone()
print("rid",r["resource_id"],"seq",r["seq"],"qtype",r["qtype"])
print("STEM:",repr(r["stem"]))
print("OPTS:",repr(r["options"]))
print("ANS:",repr(r["answer"]))
print("ANA:",repr((r["analysis"] or "")[:600]))

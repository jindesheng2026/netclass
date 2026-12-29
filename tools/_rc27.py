import sqlite3,json
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
r=c.execute("select pickable,stem,options from questions where id=1786243").fetchone()
print("#1786243 pick=",r[0])
print("  stem尾:",repr(r[1][-40:])); print("  opts:",r[2][:120])
r=c.execute("select pickable,stem,options from questions where id=20746").fetchone()
print("#20746 pick=%s 尾=%r"%(r[0],r[1][-30:]))
q=lambda s:c.execute(s).fetchone()[0]
print("池内:", q("select count(*) from questions where pickable=1"))
print("可出卷:", q("select count(*) from questions where pickable=1 and has_answer=1"))

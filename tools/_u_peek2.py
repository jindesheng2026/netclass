import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db"); c.row_factory = sqlite3.Row
for r in c.execute("select id,username,name,role,approved,disabled,created_at from users order by id desc limit 8"):
    print(dict(r))
print("待确认数:", c.execute("select count(*) from users where role!='teacher' and coalesce(approved,0)=0").fetchone()[0])

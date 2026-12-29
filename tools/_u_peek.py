import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db"); c.row_factory = sqlite3.Row
rows = c.execute("select id,username,name,role,approved,disabled from users order by id desc limit 12").fetchall()
for r in rows: print(dict(r))
print("待确认总数", c.execute("select count(*) from users where role!='teacher' and coalesce(approved,0)=0").fetchone()[0])

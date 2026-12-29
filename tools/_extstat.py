import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("ext 分布:")
for r in con.execute("select ext, count(*) from resources group by ext order by 2 desc limit 15"):
    print("  ", r)
print("subject x ext(前三):")
for r in con.execute("""select subject, ext, count(*) n from resources where subject in ('数学','物理','化学')
   group by subject, ext order by subject, n desc"""):
    print("  ", r)

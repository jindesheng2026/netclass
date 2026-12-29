import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
for rid in (850,2856,732039,715):
    print("==== 卷 %d ====" % rid)
    for r in con.execute("select id,seq,stem from questions where resource_id=? order by seq limit 3",(rid,)):
        print("  #%s %s" % (r["id"], (r["stem"] or "")[:200].replace("\n"," / ")))

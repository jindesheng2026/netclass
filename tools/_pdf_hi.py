import sqlite3, csv, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\PDF卷残缺率3_20261206.csv",encoding="utf-8-sig")))
hi=[r for r in rows if float(r["残缺率"])>=0.5]
print("≥50%% 卷数 %d，题数合计 %d" % (len(hi), sum(int(r["题数"]) for r in hi)))
from collections import Counter
print("学科:", Counter(con.execute("select subject from resources where id=?",(int(r["卷号"]),)).fetchone()[0] for r in hi))
print("\n前 12 卷（各取 1 题示例）：")
for r in hi[:12]:
    rid=int(r["卷号"]); sub=con.execute("select subject,name from resources where id=?",(rid,)).fetchone()
    q=con.execute("select id,stem from questions where resource_id=? order by seq limit 1",(rid,)).fetchone()
    print("  卷%d [%s] %s/%s题 (%.0f%%) %s" % (rid, sub[0], r["疑残"], r["题数"], float(r["残缺率"])*100, (sub[1] or "")[:30]))
    print("     #%s %s" % (q["id"], (q["stem"] or "")[:100].replace("\n"," / ")))

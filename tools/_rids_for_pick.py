"""本轮补过答案的卷，列出来准备重算 pickable"""
import sqlite3, csv, collections
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
qids = []
with open(r"E:\jin\netclass\data\export\题库体检_修复留档.csv", encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if row and row[1].startswith("回原卷补答案"):
            qids.append(int(row[0]))
print("本轮补答案题数", len(qids))
ph = ",".join("?" * len(qids))
rows = c.execute("select distinct resource_id from questions where id in (%s)" % ph, qids).fetchall()
rids = [r[0] for r in rows]
print("涉及卷", len(rids))
print(",".join(str(x) for x in rids))
n0 = c.execute("select count(*) from questions where id in (%s) and pickable=1" % ph, qids).fetchone()[0]
print("其中已 pickable=1：%d / %d" % (n0, len(qids)))
open(r"E:\jin\netclass\data\_rids.txt", "w").write(",".join(str(x) for x in rids))

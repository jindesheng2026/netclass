import sqlite3, csv, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\PDF卷残缺率3_20261206.csv",encoding="utf-8-sig")))
hi=[r for r in rows if float(r["残缺率"])>=0.5]
hi.sort(key=lambda r:(-float(r["残缺率"]), -int(r["题数"])))
out=[]
for r in hi:
    rid=int(r["卷号"])
    res=con.execute("select name,subject from resources where id=?",(rid,)).fetchone()
    q=con.execute("select id,stem from questions where resource_id=? order by seq limit 1",(rid,)).fetchone()
    out.append([rid, res[0], res[1], int(r["题数"]), int(r["疑残"]), round(float(r["残缺率"]),2), q["id"], (q["stem"] or "")[:100].replace("\n"," / ")])
p=r"E:\jin\netclass\data\export\高疑卷42_20261206.csv"
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["卷号","文件名","学科","题数","疑残","残缺率","示例题号","示例题干"]); w.writerows(out)
print("已写", p, len(out), "行\n")
for o in out:
    print("%-7s %-3s %3d题 %3.0f%% | %s" % (o[0], o[2], o[3], o[5]*100, (o[1] or "")[:52]))

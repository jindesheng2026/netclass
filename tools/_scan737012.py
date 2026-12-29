import sqlite3, json
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
rows=con.execute("select id,seq,qtype,stem,options from questions where resource_id=737012 order by seq").fetchall()
print("本卷题数", len(rows))
bad=0
for r in rows:
    try: o=json.loads(r["options"]) if r["options"] else []
    except Exception: o=[]
    n=len(o)
    marks=[]
    if r["qtype"]=="choice" and n!=4: marks.append("选项%d个"%n)
    st=r["stem"] or ""
    if "根式" in st and "√" not in st: marks.append("根号缺失")
    if marks: bad+=1
    print(" #%s seq%s %s %s | %s" % (r["id"], r["seq"], r["qtype"], ",".join(marks) or "-", st[:46].replace("\n"," ")))
print("可疑", bad, "/", len(rows))
con.close()

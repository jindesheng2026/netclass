import sys, glob, os; sys.path.insert(0,r"E:\jin\netclass")
import db
n=db.q1("select count(*) n from questions where resource_id=731663 and analysis like ?",("%\ufffd%",))["n"]
print("731663 analysis 含 FFFD:", n, "/ 总", db.q1("select count(*) n from questions where resource_id=731663")["n"])
for r in db.qall("select id,seq,substr(analysis,1,60) a from questions where resource_id=731663 and analysis like ? limit 3",("%\ufffd%",)):
    print(" ", r["id"], r["seq"], r["a"].replace("\n"," "))
print()
for p in sorted(glob.glob(r"E:\jin\netclass\data\export\*.csv")):
    b=os.path.basename(p)
    if any(k in b for k in ("A类","A 类","551","卷级","板块","重解析")):
        print(" ", b, round(os.path.getsize(p)/1024), "KB")

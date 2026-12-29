import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
print("S06 备份行", db.q1("select count(*) n from _qc_S06_bak")["n"],
      "涉及卷", db.q1("select count(distinct resource_id) n from _qc_S06_bak")["n"])
print("S05 备份涉及卷", db.q1("select count(distinct resource_id) n from _qc_S05_bak")["n"])
print()
for r in db.qall("select id,seq,analysis from questions where resource_id=731663 and analysis like ? order by seq",("%\ufffd%",)):
    print("### id",r["id"],"seq",r["seq"])
    print(r["analysis"][:300].replace("\n"," "))
    print()

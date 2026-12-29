import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
print("pickable", db.q1("select count(*) n from questions where pickable=1")["n"])
for t in ("_qc_S05_bak","_qc_S06_bak"):
    print(t, db.q1("select count(*) n from %s"%t)["n"])
print("统一质检出池", db.q1("select count(*) n from questions where txt_reason like '统一质检%'")["n"])

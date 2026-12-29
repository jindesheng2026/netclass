import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
for pat in ("%【FIG:%","%【IMG:%","%<img%","%[[IMG]]%"):
    for col in ("stem","options","answer","analysis"):
        n=db.q1("select count(*) n from questions where pickable=1 and %s like ?"%col,(pat,))["n"]
        if n: print(col, pat, n)
print("---")
print("FIG样本")
for r in db.qall("select id,substr(stem,1,120) s from questions where pickable=1 and stem like '%【FIG:%' limit 4"):
    print(" ",r["id"],r["s"].replace("\n"," "))

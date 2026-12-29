import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
for col in ("stem","options","answer","analysis"):
    n=db.q1("select count(*) n from questions where pickable=1 and %s like ?"%col,("%\ufffd%",))["n"]
    if n: print(col, n)
print("全库（含出池）", db.q1("select count(*) n from questions where stem like ? or analysis like ?",("%\ufffd%","%\ufffd%"))["n"])

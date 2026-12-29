import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
rows=db.qall("select id,stem from questions where pickable=1 and stem like '|%' and length(stem)>30")
bad=[]
for r in rows:
    lines=(r["stem"] or "").split("\n")
    tbl=[l for l in lines if l.startswith("|")]
    if len(tbl)==1 and tbl[0].count("|")>=3:
        bad.append(r["id"])
print("以 | 开头的表格段只剩 1 行:",len(bad),"/",len(rows))
json.dump(bad,open(r"E:\jin\netclass\data\export\表格只剩表头_20261214.json","w"),ensure_ascii=False)
for r in rows:
    if r["id"] in bad[:8]:
        print(" ",r["id"],(r["stem"] or "")[:80].replace("\n"," / "))

import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
rows=db.qall("select id,stem from questions where pickable=1 and stem like '%|%' and length(stem)>30")
bad=[]
for r in rows:
    lines=[l for l in (r["stem"] or "").split("\n") if l.count("|")>=2]
    if len(lines)==1 and lines[0].count("|")>=2:
        bad.append(r["id"])
print("stem 有竖线但只 1 行（疑似表格只剩表头）:",len(bad),"/",len(rows))
json.dump(bad,open(r"E:\jin\netclass\data\export\表格只剩表头_20261214.json","w"),ensure_ascii=False)
for r in rows:
    if r["id"] in bad[:6]:
        print(" ",r["id"],(r["stem"] or "")[:90].replace("\n"," / "))

import sqlite3,re,csv
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
P=re.compile(r'[×÷]\s*[-−]\s*(?:[+＋]|[)）]|$)',re.M)
rows=[]
for qid,rid,s in c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like '%×%' or stem like '%÷%')"):
    if P.search(s or ''): rows.append((qid,rid,s))
out=[]
for qid,rid,s in rows:
    if qid==1227974: continue
    c.execute("update questions set pickable=0 where id=?",(qid,))
    out.append([qid,rid,(s or '').replace("\n"," / ")[:200]])
c.commit()
p=r"E:\jin\netclass\data\export\公式摊平_运算符缺操作数_20261205.csv"
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","题干(截断)"])
    w.writerows(out)
print("出池",len(out),"题")
print("池内:",c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("有效可出卷:",c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])

import sqlite3,re,csv
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
stem="""解不等式组：
① 2x−7 < 3(x−1)
② (4/3)x + 3 ≥ 1 − (2/3)x
并写出它的最小整数解．"""
ans="x ≥ −1，最小整数解为 −1"
ana="""分别求出每一个不等式的解集，再取公共部分．
解不等式①：2x−7 < 3(x−1) → 2x−7 < 3x−3 → −x < 4 → x > −4
解不等式②：(4/3)x + 3 ≥ 1 − (2/3)x → (4/3)x + (2/3)x ≥ −2 → 2x ≥ −2 → x ≥ −1
∴ 不等式组的解集为 x ≥ −1，最小整数解为 −1．
本题考查了解一元一次不等式组，正确掌握不等式解集的确定方法是解题的关键．"""
c.execute("update questions set stem=?,answer=?,analysis=? where id=1875871",(stem,ans,ana))
c.commit(); print("已重建 #1875871")

P=re.compile(r'(?m)^\s*[ìíîï]\s*$')
out=[]
for qid,rid,s in c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like '%ì%' or stem like '%í%' or stem like '%î%' or stem like '%ï%')"):
    if qid==1875871: continue
    s=s or ''
    if not P.search(s): continue
    c.execute("update questions set pickable=0 where id=?",(qid,))
    out.append([qid,rid,s.replace("\n"," / ")[:180]])
c.commit()
p=r"E:\jin\netclass\data\export\花括号塌陷_20261205.csv"
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","题干(截断)"]); w.writerows(out)
print("出池",len(out),"题")
print("池内:",c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("有效可出卷:",c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])

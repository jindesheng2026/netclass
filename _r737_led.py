import sys, csv, re; sys.path.insert(0,r"E:\jin\netclass")
import db
def blk(q):
    s=q["seq"]
    return ("题型一 平方差判定" if s<=4 else "题型二 平方差填空" if s<=8 else "题型三 完全平方填空" if s<=12
            else "题型四 十字相乘" if s<=16 else "题型五 提公因式" if s<=20 else "二轮题型一 简便计算" if s<=24
            else "二轮题型二 求值" if s<=28 else "二轮题型三 材料" if s<=32 else "拓展培优练")
rows=[]
for rid,vname in ((737469,"17.2 用公式法分解因式（分层练习）"),(731663,"5.1 认识方程（分层练习）")):
    for q in db.qall("select id,seq,qtype,stem,answer,length(analysis) ln from questions where resource_id=? and pickable=1 order by seq",(rid,)):
        st=re.sub(r"\s+"," ",q["stem"])[:88]
        rows.append([rid,vname,q["id"],q["seq"],blk(q) if rid==737469 else "",q["qtype"],st,(q["answer"] or "")[:40],
                     q["ln"],"pickable=1" if (q["answer"] or q["ln"]>60) else "待补"])
for q in db.qall("select id,seq,stem,answer,txt_reason from questions where resource_id=737469 and pickable=0 and id>2259600 order by id"):
    pass
p=r"E:\jin\netclass\data\export\整卷重解析_两卷_20261214.csv"
with open(p,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["resource_id","卷名","题id","seq","板块","qtype","题干","答案","解析字数","状态"])
    w.writerows(rows)
print("写出",p,len(rows),"行")

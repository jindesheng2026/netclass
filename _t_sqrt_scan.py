import sqlite3,re
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=180)
KW=re.compile(r"二次根式|平方根|算术平方根|根号|根式|立方根")
rows=c.execute("""select r.id,r.name,r.subject,count(q.id) n,
 sum(case when instr(q.stem,'√')>0 then 1 else 0 end) h,
 sum(case when (instr(q.stem,'算术平方根')>0 or instr(q.stem,'二次根式')>0 or instr(q.stem,'平方根')>0 or instr(q.stem,'在实数范围内有意义')>0) then 1 else 0 end) kw
from resources r join questions q on q.resource_id=r.id
where r.subject='数学' and q.pickable=1 group by r.id having n>=3""").fetchall()
tot_vol=0; zero_vol=0; zero_q=0; all_q=0
kwvol=[]
for rid,name,subj,n,h,kw in rows:
    all_q+=n
    if h==0:
        zero_vol+=1; zero_q+=n
        if KW.search(name or "") or kw>0:
            kwvol.append((rid,name,n,kw))
print(f"数学在池卷（题>=3）: {len(rows)} 卷 / {all_q} 题")
print(f"整卷 0 个 √ 的卷: {zero_vol} 卷 / {zero_q} 题  ({100.0*zero_q/all_q:.1f}%)")
print(f"其中卷名含根式关键词 或 题干含根式关键词: {len(kwvol)} 卷")
print()
print("== 强烈疑似根号整卷丢失（卷名/题干含根式词但全卷 0 √），前 40 ==")
big=sorted(kwvol,key=lambda x:-x[2])[:40]
print(f"{'rid':>8} {'题':>4} {'关键词题':>5}  卷名")
for rid,name,n,kw in big:
    print(f"{rid:>8} {n:>4} {kw:>5}  {name[:70]}")
print()
print(f"== 该族合计: {len(kwvol)} 卷 / {sum(x[2] for x in kwvol)} 题 ==")

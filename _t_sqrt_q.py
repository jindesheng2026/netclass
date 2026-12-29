import sqlite3
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=180)
KWS=["算术平方根","二次根式","在实数范围内有意义","平方根","立方根","根号","根式"]
cond=" or ".join(["instr(q.stem,'%s')>0"%k for k in KWS])
sql=f"""select count(*) n, count(distinct q.resource_id) v,
 sum(case when q.pickable=1 then 1 else 0 end) inpool
 from questions q join resources r on r.id=q.resource_id
 where r.subject='数学' and ({cond}) and instr(q.stem,'√')=0"""
print("题级：含根式语境词且无√ ", c.execute(sql).fetchone())
sql2=sql.replace("select count(*) n, count(distinct q.resource_id) v,","select q.qtype, count(*) n, count(distinct q.resource_id) v,").replace(" from questions"," from questions")+" group by q.qtype order by n desc"
for row in c.execute(sql2): print("  ",row)
print()
sql3=f"""select count(*) n from resources r where r.subject='数学' and (instr(r.name,'根式')>0 or instr(r.name,'平方根')>0 or instr(r.name,'算术平方根')>0)"""
print("卷名含根式词卷数:", c.execute(sql3).fetchone())
print()
print("== 在池且可抽的样例 20 ==")
for row in c.execute(f"""select q.id,q.resource_id,q.seq,q.qtype,substr(q.stem,1,55) from questions q join resources r on r.id=q.resource_id
 where r.subject='数学' and ({cond}) and instr(q.stem,'√')=0 and q.pickable=1 order by q.resource_id desc limit 20"""):
    print(row)

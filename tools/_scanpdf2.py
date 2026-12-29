import sqlite3, time
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
def q(sql,*a): return con.execute(sql,a).fetchone()[0]
t=time.time()
A=q("""select count(*) from questions q join resources r on q.resource_id=r.id
  where r.ext='.pdf' and q.stem like '%根式%' and instr(q.stem,'√')=0""")
B=q("""select count(*) from questions q join resources r on q.resource_id=r.id
  where r.ext='.pdf' and (q.stem like '% + =%' or q.stem like '%= +%' or q.stem like '%= = %')""")
C=q("""select count(*) from questions q join resources r on q.resource_id=r.id
  where r.ext='.pdf' and q.stem like '%() ()%'""")
print("PDF卷 根式题无√:", A)
print("PDF卷 运算符缺项(+ =/= +):", B)
print("PDF卷 空括号连排:", C)
# 受影响卷数
D=q("""select count(distinct q.resource_id) from questions q join resources r on q.resource_id=r.id
  where r.ext='.pdf' and q.stem like '%根式%' and instr(q.stem,'√')=0""")
print("涉及卷数:", D)
print("%.1fs"%(time.time()-t))

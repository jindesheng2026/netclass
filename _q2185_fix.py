# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
NEW3='(3)【应用】如图 4，已知平面直角坐标系𝑥𝑂𝑦中有 A，B 两点，𝐴𝐵 = 4，且𝐴𝐵∥𝑥轴，二次函数𝐶₁:𝑦₁ = 2(𝑥 + ℎ)² +𝑘和𝐶₂:𝑦₂ = 𝑎(𝑥 + ℎ)² +𝑏都经过 A，B 两点，且𝐶₁和𝐶₂的顶点 P，Q 距线段𝐴𝐵的距离之和为 10，求 a 的值． 【IMG:p734497_p147_1.png】'
NEWANS='(1)图见解析，y = 1/4 x²；\n(2)方案一：①(1/2 m, n)；② 4n/m²；方案二：①(h + 1/2 m, k + n)；② 4n/m²；\n(3)a 的值为 1/2 或 −1/2．'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st,op,an,al=c.execute("select stem,options,answer,analysis from questions where id=2185047").fetchone()
    # stem：(3) 段整体重建
    k=st.index('= 2(𝑥 + ℎ)²\n(3)【应用】')
    nst=st[:k]+NEW3
    # analysis：方程组段
    i1=al.index('由题意得'); i2=al.index('∴y 与 x 的关系式')
    c0=al.rindex('𝑐 = 0',0,i1)
    nal=al[:c0]+'由题意得 c = 0，4a + 2b + c = 1，16a + 4b + c = 4，\n解得 a = 1/4，b = 0，c = 0，\n'+al[i2:]
    print('--- 新 stem 尾部 ---'); print(nst[-330:])
    print('--- 新 anl 方程段 ---')
    j=nal.index('由题意得'); print(nal[j-20:j+120])
    print('--- 新 answer ---'); print(NEWANS)
    c.execute("create table if not exists _q2185_bak as select * from questions where 0")
    c.execute("delete from _q2185_bak")
    c.execute("insert into _q2185_bak select * from questions where id=2185047")
    c.execute("update questions set stem=?,answer=?,analysis=? where id=2185047",[nst,NEWANS,nal])
    c.commit()
    print()
    print('=== 落库复核 ===')
    s2,a2,l2=c.execute("select stem,answer,analysis from questions where id=2185047").fetchone()
    print('STEM 尾:',s2[-200:])
    print('ANS :',repr(a2))
    print('备份:',c.execute("select count(*) from _q2185_bak").fetchone()[0])
    print('池量:',c.execute("select count(*) from questions where pickable=1").fetchone()[0])
rows=[(2185047,'stem','(3)段重建：删掉混入的「= 2(𝑥 + ℎ)²」，C₁/C₂ 表达式归位'),
      (2185047,'answer','答案分式拍平：y=1/4 x²、½m/n、4n/m²、a=±1/2'),
      (2185047,'analysis','方程组段重排：c=0、4a+2b+c=1、16a+4b+c=4 → a=1/4,b=0,c=0')]
p=r'E:\jin\netclass\data\export\2185047_修复_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','字段','改动']); w.writerows(rows)
print('台账',p,len(rows))

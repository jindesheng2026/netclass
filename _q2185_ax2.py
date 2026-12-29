# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st=c.execute("select stem from questions where id=2185047").fetchone()[0]
    print('修改前 ax2 处数:', st.count('𝑎𝑥2'))
    nst=st.replace('𝑎𝑥2','𝑎𝑥²')
    c.execute("update questions set stem=? where id=2185047",[nst])
    c.commit()
    s2=c.execute("select stem from questions where id=2185047").fetchone()[0]
    print('修改后 ax2 处数:', s2.count('𝑎𝑥2'), '| ax² 处数:', s2.count('𝑎𝑥²'))
rows=[(2185047,'stem','① (3)段重建：删掉混入答案「= 2(𝑥 + ℎ)²」，C₁/C₂ 表达式归位；② 𝑎𝑥2→𝑎𝑥² 共3处'),
      (2185047,'answer','分式拍平：y = 1/4 x²、(1/2 m, n)、4n/m²、(h + 1/2 m, k + n)、a = ±1/2'),
      (2185047,'analysis','整段重建 597→1150 字：补回方案二②、(3)全解、点睛；分式拍平；方程组重排'),
      (2185047,'表格','与原卷核对一致（x: 0 2 3 4 5 6 / y: 0 1 2.25 4 6.25 9），未改')]
p=r'E:\jin\netclass\data\export\2185047_修复_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','字段','改动']); w.writerows(rows)
print('台账已更新',len(rows),'条')
print('池量',c.execute("select count(*) from questions where pickable=1").fetchone()[0])

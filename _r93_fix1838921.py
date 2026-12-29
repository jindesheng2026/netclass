# -*- coding: utf-8 -*-
import sqlite3, sys, datetime
sys.path.insert(0, r"E:\jin\netclass")
DB=r"E:\jin\netclass\data\app.db"
TS=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
NEW={
 "stem":"定义一种新运算：a⊗b= a−b, (a≥b)；3b, (a<b)，则 3⊗(−1)⊗5 的结果是（）",
 "analysis":"【分析】本题考查新定义运算，理解新定义运算的含义是解本题的关键；先根据新定义计算 3⊗(−1)=4，再代入计算 4⊗5 即可．\n【详解】解：∵ a⊗b= a−b (a≥b)，3b (a<b)，\n∴ 3⊗(−1)=3−(−1)=3+1=4，\n∴ 3⊗(−1)⊗5=4⊗5=3×5=15；\n故选 A．",
}
r=c.execute("select * from questions where id=?",(1838921,)).fetchone()
for f,new in NEW.items():
    old=str(r[f] or "")
    c.execute("insert into _r93_bak(id,field,old,new,ts) values(?,?,?,?,?)",(1838921,f,old,new,TS))
    c.execute("update questions set %s=? where id=?"%f,(new,1838921))
    print("1838921",f,"backed+updated")
c.commit()
v=c.execute("select stem,answer from questions where id=?",(1838921,)).fetchone()
print("verify:",v["stem"][:50],"|",v["answer"])

# -*- coding: utf-8 -*-
import sqlite3, re
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
pairs=[('2205642','2126867'),('2205673','2126883'),('2126887','2205680')]
def norm(s): return re.sub(r'\s+','',s or '')
for a,b in pairs:
    da=con.execute("SELECT seq,stem,answer,pickable,has_answer FROM questions WHERE id=?",(a,)).fetchone()
    db=con.execute("SELECT seq,stem,answer,pickable,has_answer FROM questions WHERE id=?",(b,)).fetchone()
    if not da or not db: print(a,b,'缺失'); continue
    ss=norm(da['stem'])==norm(db['stem']); aa=norm(da['answer'])==norm(db['answer'])
    print(f"#{a} seq{da['seq']} pool={da['pickable']} ans={da['has_answer']}  vs #{b} seq{db['seq']} pool={db['pickable']} ans={db['has_answer']} | 题干同={ss} 答案同={aa}")
con.close()

# -*- coding: utf-8 -*-
import csv, os, sqlite3
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_B21复核_20261216.csv'),encoding='utf-8-sig')) if r['在池']=='是' and r['判定']=='高置信可回填']
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for r in rows[:8]:
    d=con.execute("SELECT answer,kp,has_answer FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    print(f"#{r['题目id']} kp=[{d['kp']}] ans=[{d['answer'][:30]}]")
con.close()

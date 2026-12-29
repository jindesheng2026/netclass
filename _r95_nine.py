# -*- coding: utf-8 -*-
import sqlite3, csv, os
DB=r"E:\jin\netclass\data\app.db"; OUT=r"E:\jin\netclass\data\export"
ids=["1247533","1036556","1059599","1619594","1853858","1922976","1927497","2102431","2208678"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ids:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.stem,q.options,q.answer,r.name,r.path
        FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    print("="*95)
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} ans={r['answer']}")
    print("源卷:",r["name"])
    print("题干:",(r["stem"] or "")[:110])
    print("选项:",r["options"])
con.close()

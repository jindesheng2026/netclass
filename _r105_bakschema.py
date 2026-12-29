# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r'E:\jin\netclass\data\app.db')
for t in ['_r99_bak']:
    try:
        cols=con.execute(f"PRAGMA table_info({t})").fetchall()
        print(t,'列:',[c[1] for c in cols])
        n=con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        print('行数',n)
        r=con.execute(f"SELECT * FROM {t} ORDER BY rowid DESC LIMIT 1").fetchone()
        print('样例',r)
    except Exception as e: print(t,'err',e)
# 现有出池题字段样例
print('\n在池闸门字段样例（已出池 vs 在池）:')
for q in ['2169707','2205610']:
    r=con.execute("SELECT id,pickable,has_answer,is_final,opts_bad,cond_bad,txt_bad FROM questions WHERE id=?",(q,)).fetchone()
    print(r)
con.close()

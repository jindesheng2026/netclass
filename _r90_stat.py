# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur=con.cursor()
total=cur.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
ob=cur.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0]
pick=cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1 AND is_final=1 AND has_answer=1 AND COALESCE(opts_bad,0)=0").fetchone()[0]
print("total",total,"opts_bad",ob,"组卷门槛在池",pick)
# 备份表行数
for t in ("_r89_bak","_r90_bak"):
    n=cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(t,n)
con.close()

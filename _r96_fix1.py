# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
TS=datetime.datetime.now().isoformat(timespec="seconds")
STEM="定义一种新运算：a⊗b= a−b, (a≥b)；3b, (a<b)，则 3⊗(−1)⊗5 的结果是（）"
ANA=("【分析】本题考查新定义运算，理解新定义运算的含义是解本题的关键；"
     "先根据新定义计算 3⊗(−1)=4，再代入计算 4⊗5 即可。\n"
     "【详解】解：∵ a⊗b= a−b (a≥b)，3b (a<b)，\n"
     "∴ 3⊗(−1)=3−(−1)=3+1=4，\n"
     "∴ 3⊗(−1)⊗5=4⊗5=3×5=15；\n故选 A。")
IDS=["2220920","2220946"]
con=sqlite3.connect(DB,timeout=120000); con.execute("PRAGMA busy_timeout=900000"); cur=con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS _r96_bak(id TEXT,field TEXT,old TEXT,new TEXT,ts TEXT)")
try:
    con.execute("BEGIN")
    for i in IDS:
        r=cur.execute("SELECT stem,analysis FROM questions WHERE id=?",(i,)).fetchone()
        old_stem,old_ana=r[0],r[1] or ""
        for fld,old,new in [("stem",old_stem,STEM),("analysis",old_ana,ANA)]:
            cur.execute("INSERT INTO _r96_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(i,fld,old,new,TS))
        cur.execute("UPDATE questions SET stem=?,analysis=? WHERE id=?",(STEM,ANA,i))
        print(f"#{i} 已更新 stem/analysis")
    con.commit(); print("提交")
except Exception as e:
    con.rollback(); print("回滚",repr(e))
con.close()

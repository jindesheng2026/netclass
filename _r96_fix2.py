# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
TS=datetime.datetime.now().isoformat(timespec="seconds")
IDS=["1869238","1870210","2205672","1870918","2126602","1870921","2126604"]
con=sqlite3.connect(DB,timeout=120000); con.execute("PRAGMA busy_timeout=900000"); cur=con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS _r96_bak(id TEXT,field TEXT,old TEXT,new TEXT,ts TEXT)")
def repl(t):
    return (t or "").replace("Ä","⊗") if t else t
try:
    con.execute("BEGIN")
    for i in IDS:
        r=cur.execute("SELECT stem,analysis FROM questions WHERE id=?",(i,)).fetchone()
        old_s,old_a=r[0],r[1]
        new_s,new_a=repl(old_s),repl(old_a)
        for fld,old,new in [("stem",old_s,new_s),("analysis",old_a,new_a)]:
            if old!=new:
                cur.execute("INSERT INTO _r96_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(i,fld,old,new,TS))
        cur.execute("UPDATE questions SET stem=?,analysis=? WHERE id=?",(new_s,new_a,i))
        left=(new_s+new_a).count("Ä")
        print(f"#{i} 已更新 残留Ä={left}")
    con.commit(); print("提交")
except Exception as e:
    con.rollback(); print("回滚",repr(e))
con.close()

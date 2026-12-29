# -*- coding: utf-8 -*-
import sqlite3, os, glob
for p in [r"C:\Program Files (x86)\360\360Safe\safemon\filelog.db"]:
    try:
        con=sqlite3.connect(p); cur=con.cursor()
        tabs=[r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        print(p, "size", os.path.getsize(p), "tables", tabs)
        for t in tabs:
            try:
                n=cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                print(" ", t, n)
            except Exception as e:
                print(" ", t, "err", e)
        con.close()
    except Exception as e:
        print(p, "ERR", repr(e))
# 360 事件日志目录
for d in [r"C:\ProgramData\360\evtlog", r"C:\ProgramData\360\Log"]:
    if os.path.isdir(d):
        print("DIR", d, os.listdir(d)[:20])

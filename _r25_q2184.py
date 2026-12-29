# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cols = [r[1] for r in c.execute("PRAGMA table_info(questions)").fetchall()]
print("全部列:", cols)
qid = 2184979
row = c.execute("SELECT id,pickable,is_final,opts_bad,has_answer,txt_reason FROM questions WHERE id=?", (qid,)).fetchone()
print("\n#2184979:", row)
for t in ("_p07_bak","_o26_bak","_q05_bak"):
    try:
        n = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(t, "行数", n)
    except Exception as e:
        print(t, "不存在")
c.close()

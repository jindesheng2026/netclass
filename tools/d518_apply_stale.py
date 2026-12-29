# -*- coding: utf-8 -*-
import sys, os, sqlite3
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa
con = sqlite3.connect(os.path.join(ROOT,"data","app.db"), timeout=120)
con.row_factory = sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
led=os.path.join(ROOT,"data","export","d518_gate_close.csv")
res = qa.close_gate(con, ledger=led, apply_=True)
print("出池", res["dropped"], "清过期flag", res["cleared"])
con.close()

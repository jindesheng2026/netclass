# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for fl in ("issue_r12_dup","opt_bad","answer_key_vol","analysis_shell","ans_anl_mismatch","anl_swallow"):
    r=con.execute("""SELECT COUNT(*) n, SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) p
      FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.flag=? AND f.active=1""",(fl,)).fetchone()
    print(fl,"active",r["n"],"在池",r["p"])
con.close()

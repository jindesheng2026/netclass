# -*- coding: utf-8 -*-
"""验证增量口径：注入 1 条假标记 -> 跑巡检看是否报 +1 -> 回滚"""
import sqlite3, subprocess, sys
DB = r'E:\jin\netclass\data\app.db'
PY = r'C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe'
c = sqlite3.connect(DB)
qid, flag = 1000001, 'TEST_INJECT'
c.execute("INSERT OR REPLACE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
          "VALUES(?,?,?,2,'注入验证','2026-12-10 17:30:00','test',1)", (qid, 1, flag))
c.commit(); c.close()

p = subprocess.run([PY, r'E:\jin\netclass\tools\daily_qc.py', '--no-scan'], capture_output=True,
                   text=True, encoding='utf-8', errors='ignore')
print(p.stdout.strip().splitlines()[-2])

c = sqlite3.connect(DB)
c.execute("DELETE FROM quality_flags WHERE qid=? AND flag=?", (qid, flag))
c.execute("DELETE FROM qc_baseline WHERE kind='gate' AND qid=?", (qid,))
c.commit()
print('已回滚，基线剩 gate', c.execute("SELECT COUNT(*) FROM qc_baseline WHERE kind='gate'").fetchone()[0])
c.close()

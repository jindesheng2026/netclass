# -*- coding: utf-8 -*-
"""R03 按台账口径（py_qtype_wrong）批量改 qtype=solve；dry run 默认"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass\tools')
import issue_scan as IS
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,stem,answer,analysis,qtype FROM questions "
                 "WHERE qtype='fill' AND has_answer=1 AND LENGTH(answer)>18").fetchall()
plan = [r for r in rows if IS.py_qtype_wrong(r['stem'], r['answer'], r['analysis'])]
print('候选 %d → 可改 %d 题' % (len(rows), len(plan)))
for r in plan[:4]:
    print('  #%d %s' % (r['id'], (r['stem'] or '')[-55:].replace('\n', ' ')))
if not RUN:
    print('（dry run）'); sys.exit(0)
c.execute("CREATE TABLE IF NOT EXISTS _qtype_bak_20261210 (id INTEGER PRIMARY KEY, qtype_old TEXT)")
for r in plan:
    c.execute("INSERT OR REPLACE INTO _qtype_bak_20261210(id,qtype_old) VALUES(?,?)", (r['id'], r['qtype']))
    c.execute("UPDATE questions SET qtype='solve' WHERE id=?", (r['id'],))
c.commit()
print('已改 %d 题' % len(plan))

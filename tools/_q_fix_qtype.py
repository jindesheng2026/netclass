# -*- coding: utf-8 -*-
"""R3 执行：fill 但题干无填空线且以问句结尾 → qtype 改 solve（备份 _qtype_bak_20261210）"""
import sqlite3, re, sys
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
blank = re.compile(r'_{2,}|＿{2,}|\(\s*\)|（\s*）')
rows = c.execute(
    "SELECT id, resource_id, qtype, stem, answer FROM questions WHERE qtype='fill' AND has_answer=1 "
    "AND LENGTH(answer)>18 AND (answer LIKE '%答：%' OR answer LIKE '%解：%')").fetchall()
plan = [r for r in rows
        if not blank.search(r['stem'] or '')
        and re.search(r'[？?]\s*$|[？?]', (r['stem'] or '').strip()[-30:])]
print('候选 %d，可改 %d 题' % (len(rows), len(plan)))
for r in plan[:5]:
    print('  #%d %s | %s' % (r['id'], r['qtype'], (r['stem'] or '')[-50:].replace('\n', ' ')))
if not RUN:
    print('（dry run）'); sys.exit(0)
c.execute("CREATE TABLE IF NOT EXISTS _qtype_bak_20261210 (id INTEGER PRIMARY KEY, qtype_old TEXT)")
for r in plan:
    c.execute("INSERT OR REPLACE INTO _qtype_bak_20261210(id,qtype_old) VALUES(?,?)", (r['id'], r['qtype']))
    c.execute("UPDATE questions SET qtype='solve' WHERE id=?", (r['id'],))
c.commit()
print('已改 %d 题为 solve，备份 _qtype_bak_20261210' % len(plan))

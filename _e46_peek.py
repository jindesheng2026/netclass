# -*- coding: utf-8 -*-
import sqlite3
import sys

DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
con.execute("PRAGMA busy_timeout=900000")
con.row_factory = sqlite3.Row
for qid in [1912283, 1931523, 1912894, 1913027, 1918715]:
    r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not r:
        print('#%d 不存在' % qid)
        continue
    print('=' * 90)
    print('#%d  rid=%s seq=%s qtype=%s has_answer=%s pickable=%s txt_bad=%s' % (
        qid, r['resource_id'], r['seq'], r['qtype'], r['has_answer'], r['pickable'], r['txt_bad']))
    print('STEM:', (r['stem'] or '')[:900])
    print('OPTS:', (r['options'] or '')[:400])
    print('ANS :', (r['answer'] or '')[:400])
    print('ANA :', (r['analysis'] or '')[:500])
    res = con.execute('SELECT name,path FROM resources WHERE id=?', (r['resource_id'],)).fetchone()
    if res:
        print('RES :', res['name'], '|', res['path'])

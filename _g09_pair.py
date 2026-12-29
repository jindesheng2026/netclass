# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
for rid in (733678, 733696):
    print('=' * 90, rid)
    for seq in (40, 41, 42, 93, 94, 95):
        r = cur.execute('select id,seq,qtype,stem,answer,has_answer,is_final,pickable from questions where resource_id=? and seq=?', (rid, seq)).fetchone()
        if not r:
            continue
        print('#%s seq=%s %s ans=%s final=%s pick=%s' % (r['id'], r['seq'], r['qtype'], r['has_answer'], r['is_final'], r['pickable']))
        print('   STEM:', repr(r['stem'][:200]))
        print('   ANS :', repr((r['answer'] or '')[:120]))
con.close()

# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
for qid in (1084109, 1701794, 1700868):
    r = cur.execute('select id,resource_id,seq,qtype,stem,answer,has_answer,pickable,is_final,txt_bad from questions where id=?', (qid,)).fetchone()
    if not r:
        print(qid, '不存在')
        continue
    print('=' * 80, r['id'], 'rid', r['resource_id'], 'seq', r['seq'], r['qtype'], 'ans=', r['has_answer'], 'final=', r['is_final'])
    print('STEM:', repr(r['stem']))
    print('ANS:', repr(r['answer']))
con.close()

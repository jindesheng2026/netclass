# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (1721028, 1773964, 1268517):
    r = c.execute("select id,resource_id,seq,qtype,stem,options,analysis,has_answer,pickable,"
                  "txt_bad,txt_reason,opts_bad from questions where id=?", (qid,)).fetchone()
    print('=' * 70)
    if not r:
        print(qid, 'NOT FOUND')
        continue
    print('id=%s rid=%s seq=%s type=%s has_ans=%s pickable=%s txt_bad=%s reason=%s opts_bad=%s'
          % (r[0], r[1], r[2], r[3], r[7], r[8], r[9], r[10], r[11]))
    print('STEM >>>', r[4])
    print('OPTS >>>', r[5])
    print('ANAL >>>', (r[6] or '')[:400])

# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
r = c.execute("select id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer,pickable,"
              "txt_bad,txt_reason,opts_bad,sub,score from questions where id=?", (1680999,)).fetchone()
print('id=%s rid=%s seq=%s type=%s has_ans=%s pickable=%s txt_bad=%s reason=%s opts_bad=%s sub=%s score=%s'
      % (r[0], r[1], r[2], r[3], r[8], r[9], r[10], r[11], r[12], r[13], r[14]))
print('\nSTEM >>>\n' + (r[4] or ''))
print('\nOPTS >>>', r[5])
print('\nANS >>>', (r[6] or '')[:300])
print('\nANAL >>>\n' + (r[7] or '')[:1200])

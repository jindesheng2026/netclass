# -*- coding: utf-8 -*-
import os
import re
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
r = c.execute("select id,resource_id,seq,qtype,stem,options,analysis,has_answer,pickable,images "
              "from questions where id=?", (1696682,)).fetchone()
print('id=%s rid=%s seq=%s type=%s has_ans=%s pickable=%s' % (r[0], r[1], r[2], r[3], r[7], r[8]))
print('\nSTEM >>>\n' + (r[4] or ''))
print('\nOPTS >>>', r[5])
print('\nIMAGES >>>', r[9])
print('\nANAL >>>\n' + (r[6] or '')[:300])
d = r"E:\jin\netclass\data\media\%d" % r[1]
print('\nMEDIA:')
for f in sorted(os.listdir(d))[:40]:
    p = os.path.join(d, f)
    print(' ', f, os.path.getsize(p))

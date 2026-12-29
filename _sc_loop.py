# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,answer,analysis from questions where pickable=1 and (stem like '%^(⋅)%' or stem like '%^(·)%' or stem like '%^(•)%' or answer like '%^(⋅)%' or answer like '%^(·)%' or stem like '%⋅%' or answer like '%⋅%')").fetchall()
    seen=set()
    for qid,st,an,al in rows:
        for m in re.finditer(r'.{0,12}[^\s]{0,3}[⋅·•].{0,12}',(st or '')+' '+(an or '')+' '+(al or '')):
            s=m.group(0).replace('\n','\\n')
            if s not in seen: seen.add(s); print(qid,'|',s)

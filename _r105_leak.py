# -*- coding: utf-8 -*-
import sqlite3, re, os
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for q in ['2203144','2203145','2205672','2220920','2220946']:
    r=con.execute("SELECT id,stem,options,answer,analysis,has_answer,pickable,is_final FROM questions WHERE id=?",(q,)).fetchone()
    if not r: print(q,'none'); continue
    for f in ['stem','options','answer','analysis']:
        v=r[f] or ''
        if 'Ä' in v or 'Å' in v:
            print(f"#{q} {f} 含Ä/Å | {re.sub(chr(92)+'s+',' ',v)[:70]}")
    print('   ha',r['has_answer'],'pick',r['pickable'],'final',r['is_final'])
con.close()

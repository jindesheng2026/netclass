# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for q in ['2169707','2169712','2171166']:
    d=con.execute("SELECT has_answer,pickable,is_final,opts_bad,cond_bad,txt_bad,options,answer FROM questions WHERE id=?",(q,)).fetchone()
    print(q, dict(pick=d['pickable'],final=d['is_final'],ans=d['has_answer'],optsbad=d['opts_bad'],cond=d['cond_bad'],txt=d['txt_bad']),'ans=',d['answer'])
con.close()

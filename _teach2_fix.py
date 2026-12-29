# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (928930,2096628):
        st=c.execute("select stem from _teach2_bak where id=?",[qid]).fetchone()[0]
        i=st.find(u'【即学即练1】')
        new=st[i:].strip() if i>=0 else st
        c.execute("update questions set stem=? where id=?",[new,qid])
        print(qid, repr(new[:120]), '...len', len(new))
    c.commit()
    print('ok')

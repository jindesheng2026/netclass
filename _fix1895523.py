# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select analysis,pickable,txt_bad,txt_reason,cond_bad,cond_reason,opts_bad from questions where id=1895523").fetchone()
    al=r[0] or ''
    m=re.search(r'故选：A．',al)
    print('要截断:',bool(m),'位置',m.start() if m else None,'总长',len(al))
    if m:
        al2=al[:m.end()]
        print('截后尾:',al2[-90:].replace('\n','⏎'))
        c.execute("update questions set analysis=? where id=1895523",[al2])
        c.commit()
        print('已截断，新长',len(al2))
    print('出池原因 txt_bad=%s txt_reason=%s cond_bad=%s cond_reason=%s opts_bad=%s'%(r[2],r[3],r[4],r[5],r[6]))
    fl=c.execute("select flag,sev,detail,source,active from quality_flags where qid=1895523").fetchall()
    for x in fl: print('  flag',tuple(x))

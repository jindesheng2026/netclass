# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st=c.execute("select stem from questions where id=?",[2169382]).fetchone()[0]
    new=re.sub(u'(?<=[0-9])\\s+(人数)\\s*\\|', u'\\n\\1 |', st)
    print('变了吗', new!=st)
    if new!=st:
        c.execute('update questions set stem=? where id=?',[new,2169382])
        c.commit()
    print(repr(new[-120:]))
    # 复核
    ids=[x[0] for x in c.execute("select id from _tabjoin_bak").fetchall()]
    bad=[]
    for q in ids:
        rr=c.execute("select resource_id,stem from questions where id=?",[q]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(rr[1],rr[0])
        tabs=re.findall(r'<table[^>]*>.*?</table>',out,re.S)
        if not tabs: bad.append((q,'NO_TABLE')); continue
        th=re.findall(r'<th>(.*?)</th>',tabs[0])
        h=re.sub(r'<img[^>]*>','',th[0]) if th else ''
        if len(h)>16 or re.search(u'[。．？：]',h): bad.append((q,'HEAD:'+h[:40]))
    print('终核问题:',len(bad),'/',len(ids))
    for b in bad: print('  ',b)

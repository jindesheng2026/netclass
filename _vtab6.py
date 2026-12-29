# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    qid=1101464
    st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
    new=re.sub(u'(?<=[0-9])\\s*\\|\\s*(人数|次数|频数)\\s*\\|', u'\\n\\1 |', st)
    if new!=st:
        c.execute('update questions set stem=? where id=?',[new,qid])
        c.execute('update _tab6_bak set stem=? where id=?',[new,qid])
        c.commit()
        print('1101464 再拆 OK')
    # 全批复核
    ids=[r[0] for r in c.execute("select id from _tabjoin_bak").fetchall()]
    bad=[]
    for q in ids:
        r=c.execute("select resource_id,stem from questions where id=?",[q]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(r[1],r[0])
        tabs=re.findall(r'<table[^>]*>.*?</table>',out,re.S)
        if not tabs: bad.append((q,'NO_TABLE')); continue
        t=tabs[0]
        th=re.findall(r'<th>(.*?)</th>',t)
        h=re.sub(r'<img[^>]*>','',th[0]) if th else ''
        if len(h)>16 or re.search(u'[。．？：]',h): bad.append((q,'HEAD:'+h[:36]))
    print('复核问题:',len(bad),'/',len(ids))
    for b in bad: print('  ',b)

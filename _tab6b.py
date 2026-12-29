# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _tab6_bak as select * from questions where 0')
    c.execute('delete from _tab6_bak')
    ok=[]
    for qid in (1629518,1643473):
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=re.sub(u'(?<=[0-9°])\\s+(【IMG:[^】]+】)\\s*\\|', u'\\n\\1 |', st)
        if new==st: print('!!未变',qid); continue
        c.execute('insert into _tab6_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid]); ok.append(qid)
    qid=1101464
    st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
    new=re.sub(u'(?<=[0-9])\\s+身高\\s*\\|', u'\\n身高 |', st)
    new=re.sub(u'(?<=[0-9])\\s*\\|\\s*(那么该班学生身高的众数)', u'\\n\\1', new)
    if new!=st:
        c.execute('insert into _tab6_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid]); ok.append(qid)
    qid=2169382
    st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
    lines=st.split('\n')
    ch=False
    for i,ln in enumerate(lines):
        if ln.count('|')>=2:
            head=ln.split('|',1)[0]
            if head.strip().endswith(u'】'):
                lines[i]=head.rstrip()+'\n'+ln.split('|',1)[1].lstrip(); ch=True
            break
    if ch:
        c.execute('insert into _tab6_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',['\n'.join(lines),qid]); ok.append(qid)
    c.commit()
    print('改动',ok,'备份',c.execute('select count(*) from _tab6_bak').fetchone()[0])
    for q in ok:
        s=c.execute("select stem from questions where id=?",[q]).fetchone()[0]
        print('#'+str(q),repr(s[:240])[:240])

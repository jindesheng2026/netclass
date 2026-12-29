# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db

def fix_1629518(st, rid):
    st=st.replace(u'5 【IMG:p %s'%'', u'x')  # placeholder
    return st

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _tab6_bak as select * from questions where 0')
    c.execute('delete from _tab6_bak')

    # 1) 光学表：数字/度数 后紧跟 IMG 再接竖线 -> 换行
    for qid in (1629518,1643473):
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=re.sub(u'(?<=[0-9°])\\s+(【IMG:[^】]+】)\\s*\\|', u'\\n\\1 |', st)
        assert new!=st, qid
        c.execute('insert into _tab6_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid])
        print('#'+str(qid),'光学表拆行 OK；行数',new.count('\n'))

    # 2) #1101464 身高表：三段拼一行
    qid=1101464
    st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
    new=re.sub(u'(?<=[0-9])\\s+身高\\s*\\|', u'\\n身高 |', st)
    new=re.sub(u'(?<=[0-9])\\s+(那么该班学生身高的众数)', u'\\n\\1', new)
    assert new!=st
    c.execute('insert into _tab6_bak select * from questions where id=?',[qid])
    c.execute('update questions set stem=? where id=?',[new,qid])
    print('#'+str(qid),'身高表 OK'); print(repr(new[:260]))

    # 3) #2169382 表头 = 引导句+IMG，列名在下一格
    qid=2169382
    st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
    lines=st.split('\n')
    for i,ln in enumerate(lines):
        if ln.count('|')>=2:
            head=ln.split('|',1)[0]
            if head.strip().endswith(u'】'):
                lines[i]=head.rstrip()+'\n'+ln.split('|',1)[1].lstrip()
            break
    new='\n'.join(lines)
    assert new!=st
    c.execute('insert into _tab6_bak select * from questions where id=?',[qid])
    c.execute('update questions set stem=? where id=?',[new,qid])
    print('#'+str(qid),'列名归位 OK'); print(repr(new[:260]))

    c.commit()
    print('备份',c.execute('select count(*) from _tab6_bak').fetchone()[0])

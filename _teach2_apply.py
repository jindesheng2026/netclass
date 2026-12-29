# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
OUT=[678627,928487,928674,928734,928775,928827,929069,1301338,1302043,2186442,1902689,
     1106314,1139290,1056623,1902685,1902686,1902687,2186398,2186399,1650726,1565732,
     2186567,2186585]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _teach2_bak as select * from questions where 0')
    c.execute('delete from _teach2_bak')
    ids=OUT+[1795767,928930,2096628]
    c.execute('insert into _teach2_bak select * from questions where id in (%s)' % ','.join(str(x) for x in ids))
    n=c.execute('select count(*) from _teach2_bak').fetchone()[0]
    print('备份',n)
    # 1) 出池
    c.execute("update questions set pickable=0, cond_reason='讲义伪题-知识点/方法段' where id in (%s)" % ','.join(str(x) for x in OUT))
    # 2) 截断
    for qid,mark in [(1795767,u'➢ 串知识'),(928930,u'【即学即练1】'),(2096628,u'【即学即练1】')]:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        i=st.find(mark)
        new=st[:i].rstrip() if i>0 else st
        c.execute("update questions set stem=? where id=?",[new,qid])
        print(qid,'截断后尾:',repr(new[-90:]))
    # 928930 选项D
    import json
    op=c.execute("select options from questions where id=?",[928930]).fetchone()[0]
    lst=json.loads(op)
    fixed=[s.split(u'【即学即练2】')[0].strip() if u'【即学即练2】' in s else s for s in lst]
    c.execute("update questions set options=? where id=?",[json.dumps(fixed,ensure_ascii=False),928930])
    print('928930 选项:',fixed)
    c.commit()
    print('done')

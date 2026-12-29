# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SEG=re.compile(u'【知识点|【题型|【变式|【分析】|【解答】|【易错点|【方法')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _o4mark_bak as select * from questions where 0')
    c.execute('delete from _o4mark_bak')
    c.execute('insert into _o4mark_bak select * from questions where id=?',[1729851])
    opts=json.loads(c.execute("select options from questions where id=?",[1729851]).fetchone()[0])
    new=[]
    for s in opts:
        m=SEG.search(s)
        new.append(s[:m.start()].strip() if m else s)
    an=c.execute("select analysis from questions where id=?",[1729851]).fetchone()[0]
    m=SEG.search(an)
    newan=an[:m.start()].rstrip() if m else an
    c.execute('update questions set options=?,analysis=? where id=?',[json.dumps(new,ensure_ascii=False),newan,1729851])
    c.commit()
    print('OPT:',new)
    print('ANS尾:',repr(newan[-60:]))
    print('ANS len',len(an),'->',len(newan))
    # 扫描
    cnt=0; l1=0; l2=0
    rows=c.execute("select id,options,analysis from questions where pickable=1").fetchall()
    for q,op,an2 in rows:
        o=SEG.search(op or '')
        an3=SEG.search(an2 or '')
        if o: l1+=1
        if an3: l2+=1
    print('选项含板块标记:',l1,' 解析含板块标记:',l2)

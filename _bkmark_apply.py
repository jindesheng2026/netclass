# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BK=re.compile(u'【知识点\\s*\\d|【题型\\s*\\d|【变式\\s*\\d')
BADEND=re.compile(u'[．。！？\\]）)]$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,analysis,options from questions where pickable=1").fetchall()
    a_ids=[]; a_skip=[]; o_ids=[]
    for q,an,op in rows:
        an=an or ''
        m=BK.search(an)
        if m:
            head=an[:m.start()].rstrip()
            if BADEND.search(head) and len(head)>20: a_ids.append(q)
            else: a_skip.append(q)
        if BK.search(op or ''): o_ids.append(q)
    print('解析可截',len(a_ids),'待核',len(a_skip),'选项待截',len(o_ids))
    c.execute('create table if not exists _bkmark_bak as select * from questions where 0')
    c.execute('delete from _bkmark_bak')
    c.execute('insert into _bkmark_bak select * from questions where id in (%s)' % ','.join(str(x) for x in a_ids+o_ids))
    print('备份',c.execute('select count(*) from _bkmark_bak').fetchone()[0])
    n=0
    for q in a_ids:
        an=c.execute("select analysis from questions where id=?",[q]).fetchone()[0]
        m=BK.search(an)
        c.execute("update questions set analysis=? where id=?",[an[:m.start()].rstrip(),q])
        n+=1
    # 选项
    def cut_opt(s):
        m=BK.search(s)
        if not m: return s
        head=s[:m.start()]
        # 若 head 末尾有 IMG 标记，丢弃（属下一题）
        head=re.sub(u'【IMG:[^】]*】',u'',head)
        return re.sub(r'\\s+',' ',head).strip()
    n2=0
    for q in o_ids:
        op=c.execute("select options from questions where id=?",[q]).fetchone()[0]
        lst=json.loads(op)
        new=[cut_opt(s) for s in lst]
        if any(not x for x in new):
            continue
        c.execute("update questions set options=? where id=?",[json.dumps(new,ensure_ascii=False),q])
        n2+=1
        if n2<=8: print('  ',q,new)
    c.commit()
    print('解析截断',n,'选项截断',n2)

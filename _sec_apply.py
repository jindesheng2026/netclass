# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
SEC=re.compile(u'^[一二三四五六七八九十]+、.{0,18}$')
END=re.compile(r'[。？！．.）)\]]$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    chg=[]
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1").fetchall():
        ns,na=st,anl
        for f,lab in ((st,'stem'),(anl,'analysis')):
            if not f: continue
            ls=[x.strip() for x in f.split('\n') if x.strip()]
            if len(ls)>=2 and SEC.match(ls[-1]) and not re.search(u'题|分|共',ls[-1]) and END.search(ls[-2]):
                raw=f.rstrip()
                # 只删末尾那一行
                new=raw[:raw.rfind(ls[-1])].rstrip()
                if lab=='stem': ns=new
                else: na=new
                chg.append([qid,lab,ls[-1],len(raw),len(new)])
    print('将改',len(chg))
    ids=sorted(set(x[0] for x in chg))
    for qid in ids:
        c.execute('insert into _q6_bak select * from questions where id=?',[qid])
    for qid,lab,tag,l0,l1 in chg:
        t=tuple(c.execute('select stem,analysis from questions where id=?',[qid]).fetchone())
        st,anl=t
        new=None
        for f in (st,anl):
            if not f: continue
            ls=[x.strip() for x in f.split('\n') if x.strip()]
            if len(ls)>=2 and ls[-1]==tag and END.search(ls[-2]):
                new=f.rstrip()[:f.rstrip().rfind(tag)].rstrip()
                if f==st: st=new
                else: anl=new
                break
        c.execute('update questions set stem=?,analysis=? where id=?',[st,anl,qid])
    c.commit()
    with open(r'E:\jin\netclass\data\export\小节标题黏题干_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','字段','删掉的末行','原长','新长']); wr.writerows(chg)
    print('落库完成，涉及题',len(ids))
    t=tuple(c.execute('select stem from questions where id=?',[1726639]).fetchone())
    print('1726639:',t[0][:120])

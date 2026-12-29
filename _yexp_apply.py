# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
PAT=re.compile(u'（([﹣－-]1）)(20[0-3][0-9])'.replace(u'）)(',u'）)(').replace(u'（(','（('))
PAT=re.compile(u'（([﹣－-]1)）(20[0-3][0-9])')
def fix(v):
    return PAT.sub(lambda m: u'（%s）^(%s)'%(m.group(1),m.group(2)), v)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    chg=[]; lines=[]
    for qid,st,op,an,anl in rows:
        newst=fix(st) if st else st
        newanl=fix(anl) if anl else anl
        newan=fix(an) if an else an
        newop=op
        if op:
            try: arr=json.loads(op)
            except Exception: arr=None
            if isinstance(arr,list):
                a2=[fix(x) if isinstance(x,str) else x for x in arr]
                if a2!=arr: newop=json.dumps(a2,ensure_ascii=False)
        if (newst,newop,newan,newanl)!=(st,op,an,anl):
            chg.append((qid,st,newst,op,newop,an,newan,anl,newanl))
            for o,n,lab in ((st,newst,'stem'),(an,newan,'answer'),(anl,newanl,'analysis')):
                if o!=n:
                    for m in PAT.finditer(o or ''):
                        lines.append([qid,lab,m.group(0),u'（%s）^(%s)'%(m.group(1),m.group(2))])
            if op!=newop:
                try: o1=json.loads(op); n1=json.loads(newop)
                except Exception: o1=n1=[]
                for x,y in zip(o1,n1):
                    if x!=y: lines.append([qid,'option',x,y])
    print('将改题',len(chg),'明细',len(lines))
    for qid,st,nst,op,nop,an,nan,anl,nanl in chg:
        c.execute('insert into _q6_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',[nst,nop,nan,nanl,qid])
    c.commit()
    with open(r'E:\jin\netclass\data\export\年份指数丢上标_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','字段','改前','改后']); wr.writerows(lines)
    print('已落库, 备份',c.execute('select count(*) from _q6_bak').fetchone()[0])
    for qid in (1252404,1645628,1645027):
        print(qid, c.execute('select substr(stem,1,80),substr(analysis,1,120) from questions where id=?',[qid]).fetchone())

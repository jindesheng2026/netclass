# -*- coding: utf-8 -*-
import sys, re, csv, json
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
PAIRS=[
 (u'（﹣1）4',u'（﹣1）⁴'),(u'（﹣1）6',u'（﹣1）⁶'),
 (u'（﹣2）1',u'（﹣2）¹'),(u'（﹣2）9',u'（﹣2）⁹'),
 (u'（-1）4',u'（-1）⁴'),(u'（-1）6',u'（-1）⁶'),
 (u'（-2）1',u'（-2）¹'),(u'（-2）9',u'（-2）⁹'),
]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    log=[]
    # 怀安 3 条：题干指数 + 解析丢上标
    for qid in (1646495,1724428,2118188):
        st,anl=c.execute('select stem,analysis from questions where id=?',[qid]).fetchone()
        c.execute('insert into _q6_bak select * from questions where id=?',[qid])
        ns=st.replace(u'mx|5﹣ⁿ|y', u'mx^(|5﹣n|)y')
        na=anl or ''
        na=na.replace(u'求出mn的值', u'求出mⁿ的值')
        for a,b in PAIRS: na=na.replace(a,b)
        na=re.sub(u'(?<![^\\s])mn＝（', u'mⁿ＝（', na)
        na=na.replace(u'mn＝（', u'mⁿ＝（')
        c.execute('update questions set stem=?,analysis=? where id=?',[ns,na,qid])
        log.append([qid,st,ns,'',''])
        if anl and na!=anl: log[-1][3]=anl; log[-1][4]=na
    # 汉寿 5 条：题干 y 的指数
    for qid in (1724827,1724851,1747535,1747559,2118257):
        st=c.execute('select stem from questions where id=?',[qid]).fetchone()[0]
        c.execute('insert into _q6_bak select * from questions where id=?',[qid])
        ns=st.replace(u'|m﹣ⁿ|', u'^(|m﹣n|)')
        c.execute('update questions set stem=? where id=?',[ns,qid])
        log.append([qid,st,ns,'',''])
    c.commit()
    for qid,a,b,_,_ in log:
        print(qid,'|',b)
    with open(r'E:\jin\netclass\data\export\指数上标半截_同名族_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','字段','改前','改后'])
        for qid,a,b,c1,d1 in log:
            wr.writerow([qid,'stem',a,b])
            if c1: wr.writerow([qid,'analysis',c1,d1])
    print('台账完成')

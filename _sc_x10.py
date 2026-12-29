# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
RX=re.compile(u'(\\d[\\d.]*)\\s*×\\s*10\\s*([0-9]{1,3})')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,rid,seq,st,op,an,anl,rname,subj,grade in c.execute(
        "select q.id,q.resource_id,q.seq,q.stem,q.options,q.answer,q.analysis,r.name,r.subject,r.grade "
        "from questions q join resources r on r.id=q.resource_id where q.pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f: continue
            for m in RX.finditer(f):
                i=m.start()
                a,b=m.group(1),m.group(2)
                ctx=f[max(0,i-22):i+len(m.group(0))+22].replace('\n','~')
                hint='真科学记数法' if ('.' in a and 1<=int(b)<=12) else ('疑似乘法' if (b in ('100','105','1000','10000') or int(b)<=3) else '待核')
                rows.append([qid,rid,seq,rname,subj,grade,lab,m.group(0),a,b,ctx,hint])
    print('×10<数字> 命中',len(rows),'处',len(set(x[0] for x in rows)),'题',len(set(x[1] for x in rows)),'卷')
    from collections import Counter
    print('建议分布:',Counter(x[11] for x in rows))
    print('后接数字分布 top12:',Counter(x[9] for x in rows).most_common(12))
    with open(r'E:\jin\netclass\data\export\×10未上标_按卷清单_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷ID','题序','卷名','科目','年级','字段','片段','底数','指数','上下文','建议'])
        wr.writerows(sorted(rows,key=lambda x:(x[3],x[2])))
    print('台账已写')

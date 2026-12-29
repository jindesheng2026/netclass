# -*- coding: utf-8 -*-
import sys, re, csv, json
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
FP=re.compile(r'\(\s*(-?\d+)\s*\)\s*/\s*\(\s*(-?\d+)\s*\)')
def rep(m): return '%s/%s'%(m.group(1),m.group(2))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,op in c.execute("select id,options from questions where pickable=1 and options like '%(%%' "):
        if not op or '(' not in op: continue
        k=len(FP.findall(op))
        if not k: continue
        rows.append((qid,op,k))
    print('待改 %d 题'%len(rows))
    for qid,op,k in rows[:5]: print(' ',qid,'x%d'%k,'|',op[:110])
    c.execute('create table if not exists _fpopt_bak as select * from questions where 0')
    led=[]
    for qid,op,k in rows:
        new=FP.sub(rep,op)
        try: json.loads(new)
        except Exception as e:
            print('JSON 非法，跳过',qid,e); continue
        c.execute('insert into _fpopt_bak select * from questions where id=?',[qid])
        c.execute('update questions set options=? where id=?',[new,qid])
        led.append([qid,k,op[:120],new[:120]])
    c.commit()
    print('落库 %d 题 / %d 处'%(len(led),sum(x[1] for x in led)))
    with open(r'E:\jin\netclass\data\export\选项拍平分式还原_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','处数','改前','改后']); wr.writerows(led)
    n=sum(len(FP.findall(tuple(c.execute('select options from questions where id=?',[x[0]]).fetchone())[0] or '')) for x in led)
    print('改后残留（本批内）',n)
    left=0
    for qid,op in c.execute("select id,options from questions where pickable=1 and options like '%(%)/'"): left+=len(FP.findall(op or ''))
    print('全库 options 残留',left)

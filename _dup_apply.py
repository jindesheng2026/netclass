# -*- coding: utf-8 -*-
import sys, re, collections, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
LEAD=re.compile(r'(计算下面各题|直接写出得数|解方程|化简|计算：|求下列各|先化简|解答下列各题|填空|选择|判断题|用简便方法计算|口算|看谁算得又对又快|列式计算|求未知数|脱式计算)')
def norm(s):
    s=re.sub(r'【IMG:[^】]*】','',s or '')
    return re.sub(r'\s+','',s)
def leak(stem,ans):
    if not ans: return False
    a=norm(ans)
    if len(a)<2: return False
    s=norm(stem); i=s.rfind(a)
    if i<0: return False
    return bool(re.search(r'(为|是|等于|=|：|:)$',s[max(0,i-8):i]))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for t in ('_dup_bak','_dupf_bak'):
        if not c.execute("select count(*) from sqlite_master where type='table' and name=?",[t]).fetchone()[0]:
            c.execute('create table %s as select * from questions where 0'%t)
    rows=c.execute("select resource_id,seq,stem,answer,analysis,id from questions where pickable=1").fetchall()
    g=collections.defaultdict(list)
    for rid,seq,st,an,al,qid in rows:
        n=norm(st)
        if len(n)<25: continue
        if LEAD.fullmatch(n[:24]) or (len(n)<40 and LEAD.search(n)): continue
        g[(rid,n)].append(dict(id=qid,seq=seq,ans=an or '',al=al or '',leak=leak(st or '',an or ''),st=st or ''))
    dups={k:v for k,v in g.items() if len(v)>1}
    before=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    out_rows=[]; fill_rows=[]
    for k,v in dups.items():
        rid=k[0]
        keep=min([x for x in v if not x['leak']] or v,key=lambda x:x['seq'])
        rest=[x for x in v if x['id']!=keep['id']]
        na=keep['ans']; nal=keep['al']
        if not na: na=next((x['ans'] for x in rest if x['ans']),'')
        if not nal: nal=next((x['al'] for x in rest if x['al']),'')
        if na!=keep['ans'] or nal!=keep['al']:
            c.execute('insert into _dupf_bak select * from questions where id=?',[keep['id']])
            c.execute('update questions set answer=?,analysis=? where id=?',[na,nal,keep['id']])
            fill_rows.append([keep['id'],rid,keep['seq'],'answer' if na!=keep['ans'] else '', 'analysis' if nal!=keep['al'] else '', clean(na)[:120]])
        for x in rest:
            c.execute('insert into _dup_bak select * from questions where id=?',[x['id']])
            c.execute('update questions set pickable=0 where id=?',[x['id']])
            out_rows.append([x['id'],rid,x['seq'],keep['id'],keep['seq'],clean(x['st'])[:120]])
    c.commit()
    after=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    print('去重组',len(dups),'出池',len(out_rows),'回填',len(fill_rows))
    print('池',before,'->',after)
    p1=r'E:\jin\netclass\data\export\卷内重复_出池_20261214.csv'
    with open(p1,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['出池qid','rid','seq','保留qid','保留seq','题干摘要']); w.writerows(sorted(out_rows,key=lambda x:(x[1],x[2])))
    p2=r'E:\jin\netclass\data\export\卷内重复_回填_20261214.csv'
    with open(p2,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','补答案','补解析','答案摘要']); w.writerows(sorted(fill_rows,key=lambda x:(x[1],x[2])))
    print('台账',p1,p2)
    print('1762981 现在 pickable',c.execute('select pickable from questions where id=1762981').fetchone()[0])
    print('1762957 现在 answer/analysis',tuple(c.execute('select answer,length(analysis) from questions where id=1762957').fetchone()))

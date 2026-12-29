import sqlite3, csv, json, re
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv',encoding='utf-8-sig')))
ids=[int(r['卷id']) for r in rows]; lvl={int(r['卷id']):r['级别'] for r in rows}
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
W=re.compile(r'[\u4e00-\u9fa5]°\s|°\s*[\u4e00-\u9fa5]')
GAP=re.compile(r'[\u4e00-\u9fa5]\s{2,}[\u4e00-\u9fa5]')
hit=0; tot=0; bylevel={}
detail=[]
for i in range(0,len(ids),400):
    part=ids[i:i+400]
    for qid,rid,qt,stem,opt in cur.execute("select q.id,q.resource_id,q.qtype,q.stem,q.options from questions q where q.resource_id in (%s)"%','.join('?'*len(part)),part):
        tot+=1; s=stem or ''; bad=None
        a=s.count('（')+s.count('('); b=s.count('）')+s.count(')')
        if a!=b: bad='题干括号不配对'
        elif W.search(s): bad='题干公式处乱插°'
        elif GAP.search(s): bad='题干字母被删留空位'
        elif qt=='choice':
            try: o=json.loads(opt or '[]')
            except Exception: o=[]
            if len(o)<3 or any(not (x or '').strip() for x in o): bad='选项塌陷'
        if bad:
            hit+=1; bylevel[lvl[rid]]=bylevel.get(lvl[rid],0)+1
            detail.append((qid,rid,lvl[rid],bad,s[:50]))
print('卷内题 %d，题级命中 %d'%(tot,hit), bylevel)
for d in detail[:6]: print(' ',d[0],d[1],d[2],d[3],'|',d[4])
with open(r'E:\jin\netclass\data\export\公式失效_题级出池_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷级别','原因','题干前50']); w.writerows(detail)
print('quality 现状分布：')
for r in cur.execute("select case when quality is null then 'null' when quality>=45 then '>=45' else '<45' end k,count(*) from resources where id in (%s) group by 1"%','.join('?'*len(ids)),ids): print(' ',r)

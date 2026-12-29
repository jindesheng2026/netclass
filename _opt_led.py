# -*- coding: utf-8 -*-
import sys, re, json, os, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
FNRE=re.compile(r'p\d+_\d{3}(?:_\d+_\d+)?\.png')
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,rid,seq,op,name in c.execute("select q.id,q.resource_id,q.seq,q.options,r.name from questions q join resources r on r.id=q.resource_id where q.id in (select id from _optback_bak) order by q.resource_id,q.seq").fetchall():
        arr=json.loads(c.execute('select options from questions where id=?',[qid]).fetchone()[0] or '[]')
        pos=None; fn=None
        for i,x in enumerate(arr):
            for m in FNRE.finditer(x or ''):
                if m.group(0) not in (op or ''): pos=i; fn=m.group(0)
        rows.append([qid,rid,seq,('ABCD'[pos] if pos is not None else ''),fn or '',clean(name or '')])
    p1=r'E:\jin\netclass\data\export\选项丢失_回填_20261213.csv'
    with open(p1,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','补入位置','补入文件','卷名']); w.writerows(rows)
    print('回填台账',len(rows))
    out=[]
    for qid,rid,seq,op,name in c.execute("select q.id,q.resource_id,q.seq,q.options,r.name from questions q join resources r on r.id=q.resource_id where q.id in (select id from _optmiss_out_bak) order by q.resource_id,q.seq").fetchall():
        try: arr=json.loads(op or '[]')
        except Exception: arr=[]
        if len(arr)!=4: why='选项数 %d'%len(arr)
        else:
            known=[m.group(0) for x in arr for m in FNRE.finditer(x or '')]
            why='非纯图片选项（缺项为文字）' if len(known)!=3 else '纯图选项但候选图不存在/已被引用'
        out.append([qid,rid,seq,why,clean(name or '')])
    p2=r'E:\jin\netclass\data\export\选项丢失_出池_20261213.csv'
    with open(p2,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','原因','卷名']); w.writerows(out)
    print('出池台账',len(out))
    print('池',c.execute('select count(*) from questions where pickable=1').fetchone()[0])

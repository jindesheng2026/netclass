# -*- coding: utf-8 -*-
import sys, re, csv, collections, os
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u922d\\u923b\\u922f\\u922e]')
RIDS=[734387,734382,732027,734392,734391]
def clean(s): return ''.join(ch for ch in s if not (0xD800 <= ord(ch) <= 0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    out={}
    for rid in RIDS:
        rows=c.execute("select q.id,q.seq,q.stem,q.answer,q.analysis from questions q where q.resource_id=? and q.pickable=1",[rid]).fetchall()
        tot=len(rows)
        for qid,seq,st,an,al in rows:
            blob=(st or '')+'|'+(an or '')+'|'+(al or '')
            ms=BAD.findall(blob)
            ty=[]
            if ms: ty.append('sym:%d'%len(ms))
            if '掳' in blob: ty.append('deg:%d'%blob.count('掳'))
            if '伪' in blob: ty.append('alpha:%d'%blob.count('伪'))
            if ty: out[qid]=(rid,seq,'+'.join(ty))
        print('rid %s 池内 %d 卷内命中 %d'%(rid,tot,sum(1 for v in out.values() if v[0]==rid)))
    print('合计待出池',len(out))
    p=r'E:\jin\netclass\data\export\符号字体损坏_出池清单_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','损坏标记','卷名'])
        for qid,(rid,seq,ty) in sorted(out.items(), key=lambda x:(x[1][0],x[1][1])):
            nm=c.execute('select name from resources where id=?',[rid]).fetchone()[0]
            w.writerow([qid,rid,seq,ty,clean(nm)])
    print('台账',p)

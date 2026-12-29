# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import qa
def q(st,op='[]',an='',al='',gr='九年级'):
    return {'id':1,'resource_id':1,'seq':1,'qtype':'fill','stem':st,'options':op,'answer':an,'analysis':al,'_grade':gr,'_subject':'数学'}
cases=[
 ('必须改：标准系数', q('某数用科学记数法表示为 1.3×107，则原数是','["13×106","1.3×107","1.3×108","0.13×108"]','B')),
 ('必须改：题面带“科学记数法”且系数13', q('把 13×106 写成科学记数法形式')),
 ('不动：×100 真乘法', q('计算 3×100 的结果是')),
 ('不动：接力赛带单位', q('4×100米接力赛中，每人跑100米')),
 ('不动：小学口算', q('直接写出得数：0.45×101=','','500','',gr='五年级')),
 ('不动：系数13 且题面没提科学记数法', q('某工厂去年产量 13×106 吨')),
 ('不动：单处且无科学记数法字样', q('结果是 5×103 米')),
]
for lab,c in cases:
    r=qa.c_sci_sup(c,{})
    if r is None: print('%-42s -> None（不动）'%lab)
    else: print('%-42s -> %s | stem改:%s'%(lab,r['detail'],r['patch']['stem'][:40]))
print()
print('=== 现库回归：已修过的题不应再命中 ===')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hit=0; n=0
    for qid,rid,st,op,an,al in c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis from questions q where q.pickable=1"):
        n+=1
        g=c.execute('select grade from resources where id=?',[rid]).fetchone()
        qq={'id':qid,'resource_id':rid,'seq':0,'qtype':'x','stem':st or '','options':op or '','answer':an or '','analysis':al or '','_grade':(g[0] if g else '') or '','_subject':''}
        if qa.c_sci_sup(qq,{}): hit+=1
    print('池内 %d 题，仍命中 %d 题'%(n,hit))

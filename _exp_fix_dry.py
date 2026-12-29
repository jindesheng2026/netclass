# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0,r'E:\jin\netclass')
os.environ['PARSE_QEDGE']='1'; os.environ['PARSE_SECT']='1'
import db, parser
MAP={}
for ch,base in zip('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789'): MAP[ord(ch)]=base
for ch,base in zip('₀₁₂₃₄₅₆₇₈₉', '0123456789'): MAP[ord(ch)]=base
def norm(s):
    return (s or '').translate(MAP)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select id,path,name,ext,subject,grade from resources where id=735578').fetchone()
    res=parser.parse_resource({'id':r[0],'path':r[1],'name':r[2],'ext':r[3],'subject':r[4],'grade':r[5]})
    new=[q for q in (res[1] or [])]
    old=c.execute('select id,seq,stem,analysis from questions where resource_id=735578 order by seq').fetchall()
print('新',len(new),'旧',len(old))
def merge(old_s,new_s):
    """按位置只把上/下标字符覆盖进去，其余保持旧串"""
    if not old_s or not new_s: return None
    no,nn=norm(old_s),norm(new_s)
    if len(no)!=len(nn) or no!=nn: return None
    out=list(old_s)
    for i,(a,b) in enumerate(zip(old_s,new_s)):
        if a!=b:
            out[i]=b
    return ''.join(out)
newkeys={}
for q in new:
    newkeys.setdefault(norm(q.get('stem') or ''), []).append(q)
found=0
plan=[]
for qid,seq,st,an in old:
    cands=newkeys.get(norm(st or ''))
    if not cands: continue
    ng=cands[0]
    ns=merge(st, ng.get('stem') or '')
    na=merge(an or '', ng.get('analysis') or '') if (an and ng.get('analysis')) else None
    if ns and ns!=st:
        plan.append((qid,seq,st,ns,an,na)); found+=1
print('可修',found)
for p in plan[:30]:
    print('--qid=%s seq=%s'%(p[0],p[1]))
    print('   旧:',repr(p[2])[:100])
    print('   新:',repr(p[3])[:100])

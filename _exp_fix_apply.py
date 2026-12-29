# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0,r'E:\jin\netclass')
os.environ['PARSE_QEDGE']='1'; os.environ['PARSE_SECT']='1'
import db, parser
MAP={}
for ch,base in zip('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789'): MAP[ord(ch)]=base
for ch,base in zip('₀₁₂₃₄₅₆₇₈₉','0123456789'): MAP[ord(ch)]=base
def norm(s): return (s or '').translate(MAP)
def strip_tag(s): return re.sub(u'\\n【[^】]*】[．.]*$','',s or '')
def merge(old_s,new_s):
    if not old_s or not new_s: return None
    no,nn=norm(old_s),norm(new_s)
    if len(no)!=len(nn) or no!=nn: return None
    return ''.join(b if a!=b else a for a,b in zip(old_s,new_s))
SUB=['⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉']
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select id,path,name,ext,subject,grade from resources where id=735578').fetchone()
    res=parser.parse_resource({'id':r[0],'path':r[1],'name':r[2],'ext':r[3],'subject':r[4],'grade':r[5]})
    new=res[1] or []
    old=c.execute('select id,seq,stem,answer,analysis from questions where resource_id=735578 order by seq').fetchall()
    nk={}
    for q in new: nk.setdefault(norm(q.get('stem') or ''),[]).append(q)
    nk2={}
    for q in new: nk2.setdefault(norm(strip_tag(q.get('stem') or '')),[]).append(q)
    plan=[]
    for qid,seq,st,an,al in old:
        tgt=None; src=None
        cands=nk.get(norm(st or ''))
        if cands: tgt=st; src=cands[0].get('stem') or ''
        else:
            c2=nk2.get(norm(strip_tag(st or '')))
            if c2: tgt=strip_tag(st); src=strip_tag(c2[0].get('stem') or '')
        if not tgt: continue
        ns=merge(tgt,src)
        if ns and ns!=tgt: plan.append((qid,seq,tgt,ns))
    print('待修',len(plan))
    c.execute('drop table if exists _exp_txt_bak')
    c.execute('create table _exp_txt_bak(id integer primary key, seq int, stem text)')
    for qid,seq,oldt,newt in plan:
        c.execute('insert into _exp_txt_bak values(?,?,?)',[qid,seq,oldt])
        c.execute('update questions set stem=? where id=?',[newt,qid])
    c.commit()
    print('已改',c.execute('select count(*) from _exp_txt_bak').fetchone()[0],'条；池内',c.execute('select sum(pickable) from questions where resource_id=735578').fetchone()[0])

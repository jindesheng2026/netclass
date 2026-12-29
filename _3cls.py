# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
R_PAGE=re.compile(r'(^|\n)\s*页\s*(\n|$)')
R_SECTT=re.compile(r'【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*')
R_ASK=re.compile(r'（）|\(\)|____|＿|？|\?|求|计算|解：|证明|判断|化简|选择')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,resource_id,stem,analysis,pickable,has_answer,length(stem) from questions").fetchall()
print('总题',len(rows))
a=b=cc=d=0; pool={'page':0,'sect':0,'lect':0}
for qid,rid,st,an,pk,ha,L in rows:
    st=st or ''; an=an or ''
    p = bool(R_PAGE.search(st) or R_PAGE.search(an))
    s = bool(R_SECTT.search(st[-30:] if st else ''))
    lec = (L<=45 and ha==1 and not R_ASK.search(st) and not R_SECTT.search(st))
    if p: a+=1; pool['page']+= pk or 0
    if s: b+=1; pool['sect']+= pk or 0
    if lec: cc+=1; pool['lect']+= pk or 0
print('A 页脚「页」残留: %d（池内 %d）'%(a,pool['page']))
print('B 尾部【题型/考点】残留: %d（池内 %d）'%(b,pool['sect']))
print('C 短讲义句冒充题(≤45字/无提问/有答案): %d（池内 %d）'%(cc,pool['lect']))

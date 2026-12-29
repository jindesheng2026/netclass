# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
R_PAGE=re.compile(r'(^|\n)\s*页\s*(\n|$)')
R_SECTT=re.compile(r'【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*')
R_ASK=re.compile(r'（）|\(\)|____|＿|？|\?|求|计算|解：|证明|判断|化简|选择')
def cl(s,n):
    s=(s or '').replace('\n',' ⏎ ')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,resource_id,seq,stem,analysis,pickable,has_answer from questions where pickable=1").fetchall()
A=[r for r in rows if R_PAGE.search(r[3] or '') or R_PAGE.search(r[4] or '')]
B=[r for r in rows if R_SECTT.search((r[3] or '')[-30:])]
C=[r for r in rows if len(r[3] or '')<=45 and r[6]==1 and not R_ASK.search(r[3] or '') and not R_SECTT.search(r[3] or '')]
print('池内 A%d B%d C%d'%(len(A),len(B),len(C)))
for name,arr in (('A页',A),('B题型',B),('C短句',C)):
    print('#### ',name)
    random.seed(21)
    for r in random.sample(arr,8):
        print('  qid=%s rid=%s | 题:%s'%(r[0],r[1],cl(r[3],70)))
        if name=='A页': print('     解析片段:',cl(R_PAGE.split(r[4] or '')[0][-40:] if r[4] else '',40),'…→',cl(r[4],90)[-60:])
